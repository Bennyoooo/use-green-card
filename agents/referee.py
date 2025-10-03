"""
Referee Discovery Agent - Find and rank potential referees
"""
from typing import Dict, List, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import config
from utils.scholarly_api import get_scholar_client


class RefereeDiscoveryAgent:
    """Discover and evaluate potential referees for NIW petition"""

    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.GPT4_MODEL,
            temperature=config.NARRATIVE_TEMPERATURE,
            openai_api_key=config.OPENAI_API_KEY
        )
        self.scholar_client = get_scholar_client()

    def discover_referees(self, applicant_name: str, publications: List[Dict],
                         cv_data: Dict) -> List[Dict]:
        """
        Discover potential referees from multiple sources

        Args:
            applicant_name: Applicant's full name
            publications: List of publications
            cv_data: Parsed CV data

        Returns:
            List of potential referees with scores
        """
        all_referees = {}

        # 1. Get coauthors and citers from scholarly APIs
        academic_referees = self.scholar_client.find_potential_referees(
            applicant_name,
            publications
        )

        for ref in academic_referees:
            name = ref.get('name')
            if name:
                all_referees[name] = ref

        # 2. Extract from CV (supervisors, collaborators mentioned)
        cv_referees = self._extract_referees_from_cv(cv_data)
        for ref in cv_referees:
            name = ref.get('name')
            if name and name not in all_referees:
                all_referees[name] = ref

        # 3. Rank and score referees
        referee_list = list(all_referees.values())
        scored_referees = self._score_referees(referee_list, applicant_name)

        # Sort by score
        scored_referees.sort(key=lambda x: x.get('priority_score', 0), reverse=True)

        return scored_referees

    def _extract_referees_from_cv(self, cv_data: Dict) -> List[Dict]:
        """
        Extract potential referees mentioned in CV using LLM

        Args:
            cv_data: Parsed CV data

        Returns:
            List of referee candidates
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Analyze the CV and extract names of potential referees - people who could
write strong recommendation letters.

Look for:
- PhD advisors/supervisors
- Postdoc mentors
- Collaborators
- Department heads
- Senior colleagues
- People mentioned in acknowledgments

Return JSON array with:
- name
- relationship (advisor, collaborator, etc.)
- context (where/how they're mentioned)

Only include people who appear to be senior/established researchers."""),
            ("user", "CV Data:\n{cv_data}\n\nExtract potential referees:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"cv_data": str(cv_data)[:4000]})

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            return []

    def _score_referees(self, referees: List[Dict], applicant_name: str) -> List[Dict]:
        """
        Score and rank referees based on multiple criteria

        Scoring factors:
        - Relationship strength (coauthor > citer > independent)
        - Academic metrics (h-index, citations)
        - Institution prestige
        - Number of shared works
        """
        for referee in referees:
            score = 0.0

            # Relationship score
            relationship = referee.get('relationship', '')
            if relationship == 'coauthor':
                score += 0.4
            elif relationship == 'mentor' or relationship == 'advisor':
                score += 0.5
            elif relationship == 'citer':
                score += 0.3
            else:
                score += 0.2

            # Shared work score
            shared_work = referee.get('shared_publications', []) or referee.get('cited_papers', [])
            if shared_work:
                score += min(0.3, len(shared_work) * 0.1)

            # Academic metrics score (if available)
            h_index = referee.get('h_index', 0) or referee.get('hindex', 0)
            if h_index:
                if h_index >= 30:
                    score += 0.2
                elif h_index >= 15:
                    score += 0.15
                elif h_index >= 10:
                    score += 0.1

            # Add base relevance score if present
            if 'relevance_score' in referee:
                score = (score + referee['relevance_score']) / 2

            referee['priority_score'] = min(1.0, score)

        return referees

    def enrich_referee_data(self, referee: Dict) -> Dict:
        """
        Enrich referee data with additional information from scholarly APIs

        Args:
            referee: Basic referee info

        Returns:
            Enhanced referee data
        """
        name = referee.get('name')
        if not name:
            return referee

        # Try to get detailed info from Google Scholar
        scholar_data = self.scholar_client.search_author(name)

        if scholar_data:
            referee.update({
                'affiliation': scholar_data.get('affiliation'),
                'email': scholar_data.get('email'),
                'h_index': scholar_data.get('hindex'),
                'citation_count': scholar_data.get('citedby'),
                'interests': scholar_data.get('interests', []),
                'homepage': scholar_data.get('homepage')
            })

        return referee

    def categorize_referees(self, referees: List[Dict], applicant_name: str) -> Dict:
        """
        Categorize referees into different types for balanced reference letters

        Categories:
        - Independent experts (don't know applicant personally)
        - Collaborators (coauthors)
        - Mentors (advisors, supervisors)
        - Peers (same field, similar level)

        Args:
            referees: List of referees
            applicant_name: Applicant name

        Returns:
            Dict with categorized referees
        """
        categorized = {
            'independent': [],
            'collaborators': [],
            'mentors': [],
            'peers': []
        }

        for referee in referees:
            relationship = referee.get('relationship', '').lower()

            if relationship in ['advisor', 'mentor', 'supervisor']:
                categorized['mentors'].append(referee)
            elif relationship == 'coauthor' or referee.get('shared_publications'):
                categorized['collaborators'].append(referee)
            elif relationship == 'citer':
                categorized['independent'].append(referee)
            else:
                categorized['peers'].append(referee)

        return categorized

    def recommend_referee_mix(self, categorized_referees: Dict,
                            target_count: int = 5) -> List[Dict]:
        """
        Recommend optimal mix of referees

        Best practice: Mix of independent and collaborators
        - 2-3 independent experts
        - 1-2 close collaborators
        - 0-1 mentor/advisor

        Args:
            categorized_referees: Categorized referee dict
            target_count: Target number of referees (default 5)

        Returns:
            Recommended list of referees
        """
        recommended = []

        # Add top independent experts
        independent = categorized_referees.get('independent', [])[:2]
        recommended.extend(independent)

        # Add top collaborators
        collaborators = categorized_referees.get('collaborators', [])[:2]
        recommended.extend(collaborators)

        # Add mentor if available
        mentors = categorized_referees.get('mentors', [])[:1]
        recommended.extend(mentors)

        # Fill remaining slots with highest scored
        if len(recommended) < target_count:
            peers = categorized_referees.get('peers', [])
            remaining = target_count - len(recommended)
            recommended.extend(peers[:remaining])

        return recommended[:target_count]

    def generate_referee_profile(self, referee: Dict) -> str:
        """
        Generate a profile summary for a referee

        Args:
            referee: Referee data

        Returns:
            Formatted profile text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Create a brief professional profile (2-3 sentences) for this referee
that highlights why they are credible and suitable for writing a recommendation letter.

Focus on:
- Their position and institution
- Their expertise and standing in the field
- Their relationship to the applicant
- Why their endorsement carries weight"""),
            ("user", "Referee Data:\n{referee}\n\nProfile:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"referee": str(referee)})

        return result.content
