"""
Impact Narrative Agent - Generate compelling NIW arguments
"""
from typing import Dict, List
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate
import config


class ImpactNarrativeAgent:
    """Generate impact narratives for NIW petition"""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=config.CLAUDE_MODEL,
            temperature=config.NARRATIVE_TEMPERATURE,
            anthropic_api_key=config.ANTHROPIC_API_KEY
        )

    def generate_niw_arguments(self, profile: Dict, achievements: List[Dict],
                              impact_data: Dict) -> Dict:
        """
        Generate arguments for all three NIW prongs

        Args:
            profile: User profile with background, expertise
            achievements: List of key achievements
            impact_data: Research impact metrics (citations, h-index, etc.)

        Returns:
            Dict with arguments for each prong
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert immigration attorney specializing in NIW (National Interest Waiver) petitions.

Generate compelling, well-structured arguments for the three NIW prongs:

**Prong 1: Substantial Merit and National Importance**
Demonstrate that the proposed endeavor has substantial merit and national importance.
Focus on:
- Significance of the field
- Potential impact on US economy, health, education, or technology
- Alignment with national priorities
- Broader societal benefits

**Prong 2: Well-Positioned to Advance the Endeavor**
Show that the applicant is well-positioned to advance the proposed endeavor.
Focus on:
- Educational credentials and specialized knowledge
- Track record of success (publications, patents, awards)
- Recognition by peers and experts
- Unique qualifications
- Past achievements demonstrating capability

**Prong 3: Balance of Factors - Beneficial to Waive Job Offer**
Argue that on balance, it would be beneficial to the United States to waive the job offer requirement.
Focus on:
- National scope of work
- Ability to continue work independently
- Urgency and importance to US interests
- Impracticality of labor certification
- Unique expertise not easily replaceable

Use formal, persuasive legal writing. Be specific and cite evidence where possible."""),
            ("user", """Generate NIW arguments for the following applicant:

**Profile:**
{profile}

**Key Achievements:**
{achievements}

**Research Impact Metrics:**
{impact_data}

Provide detailed arguments for each of the three prongs in JSON format:
{{
  "prong_1": {{
    "argument": "main argument text",
    "key_points": ["point 1", "point 2", ...],
    "supporting_evidence": ["evidence 1", "evidence 2", ...]
  }},
  "prong_2": {{ ... }},
  "prong_3": {{ ... }}
}}""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "profile": str(profile),
            "achievements": str(achievements),
            "impact_data": str(impact_data)
        })

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            # Fallback: return as plain text
            return {
                "prong_1": {"argument": result.content},
                "prong_2": {"argument": ""},
                "prong_3": {"argument": ""}
            }

    def generate_field_importance_statement(self, field: str,
                                           research_areas: List[str]) -> str:
        """
        Generate statement about the importance of the applicant's field

        Args:
            field: Main field of expertise
            research_areas: Specific research areas

        Returns:
            Formal statement about field importance
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Write a formal, compelling statement (2-3 paragraphs) about the importance
of the given field to US national interests.

Focus on:
- Economic impact
- Healthcare/public health benefits
- Technological advancement
- National security (if relevant)
- Educational benefits
- Alignment with US government priorities

Use authoritative tone with specific examples where possible."""),
            ("user", """Field: {field}
Research Areas: {research_areas}

Write importance statement:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "field": field,
            "research_areas": ", ".join(research_areas)
        })

        return result.content

    def generate_achievement_narrative(self, achievement: Dict) -> str:
        """
        Transform an achievement into compelling narrative form

        Args:
            achievement: Achievement dict with description, metrics, etc.

        Returns:
            Narrative paragraph
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Transform the achievement data into a compelling narrative paragraph
suitable for a legal petition.

Use third-person perspective ("The applicant...", "Dr. X...").
Emphasize impact, significance, and recognition.
Be specific about metrics and outcomes.
Use formal, professional language."""),
            ("user", "Achievement:\n{achievement}\n\nNarrative:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"achievement": str(achievement)})

        return result.content

    def synthesize_expertise_statement(self, cv_data: Dict,
                                      publications: List[Dict]) -> str:
        """
        Generate comprehensive expertise statement

        Args:
            cv_data: Parsed CV data
            publications: List of publications

        Returns:
            Formal expertise statement (3-4 paragraphs)
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Write a comprehensive expertise statement for an NIW petition.

Structure:
1. Opening: Introduce the applicant's credentials and position
2. Educational background and specialized training
3. Research contributions and publications
4. Recognition and impact

Use formal academic/legal writing style.
Emphasize unique qualifications and national importance of work.
Be specific about achievements and metrics."""),
            ("user", """CV Data:
{cv_data}

Publications:
{publications}

Generate expertise statement:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "cv_data": str(cv_data)[:3000],
            "publications": str(publications)[:2000]
        })

        return result.content

    def generate_impact_summary(self, metrics: Dict) -> str:
        """
        Generate summary of research impact

        Args:
            metrics: Impact metrics (citations, h-index, etc.)

        Returns:
            Formatted impact summary
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Create a concise but impactful summary (1-2 paragraphs) of the applicant's
research impact based on the metrics provided.

Interpret the metrics in context:
- What do these numbers mean in the field?
- How do they compare to peers?
- What do they indicate about influence and recognition?

Use persuasive language appropriate for legal petition."""),
            ("user", "Metrics:\n{metrics}\n\nImpact Summary:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"metrics": str(metrics)})

        return result.content

    def generate_future_contributions_statement(self, profile: Dict,
                                               past_work: List[str]) -> str:
        """
        Generate statement about future contributions to US

        Args:
            profile: User profile
            past_work: List of past work descriptions

        Returns:
            Future contributions statement
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Write a compelling statement (2-3 paragraphs) about the applicant's
planned future contributions to the United States.

Address:
- How past work positions them for future impact
- Specific areas of intended research/work
- Potential benefits to US national interests
- Why their work requires them to be in the US

Be forward-looking but grounded in demonstrated capability."""),
            ("user", """Profile:
{profile}

Past Work:
{past_work}

Future Contributions Statement:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "profile": str(profile),
            "past_work": str(past_work)
        })

        return result.content
