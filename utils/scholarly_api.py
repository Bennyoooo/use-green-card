"""
Google Scholar and Semantic Scholar API utilities
"""
from typing import Dict, List, Optional
import requests
from scholarly import scholarly
import time
import config


class ScholarAPIClient:
    """Client for academic APIs (Google Scholar, Semantic Scholar)"""

    def __init__(self):
        self.semantic_scholar_base = "https://api.semanticscholar.org/graph/v1"
        self.headers = {}
        if config.SEMANTIC_SCHOLAR_API_KEY:
            self.headers["x-api-key"] = config.SEMANTIC_SCHOLAR_API_KEY

    # Google Scholar methods (using scholarly library)
    def search_author(self, author_name: str) -> Optional[Dict]:
        """Search for author on Google Scholar"""
        try:
            search_query = scholarly.search_author(author_name)
            author = next(search_query, None)

            if author:
                # Fill in details
                author_filled = scholarly.fill(author)
                return self._format_scholar_author(author_filled)

            return None
        except Exception as e:
            print(f"Error searching author: {e}")
            return None

    def get_author_publications(self, author_name: str, max_pubs: int = 50) -> List[Dict]:
        """Get publications for an author"""
        try:
            search_query = scholarly.search_author(author_name)
            author = next(search_query, None)

            if not author:
                return []

            author_filled = scholarly.fill(author)
            publications = []

            for i, pub in enumerate(author_filled.get('publications', [])):
                if i >= max_pubs:
                    break

                try:
                    pub_filled = scholarly.fill(pub)
                    publications.append(self._format_publication(pub_filled))
                    time.sleep(0.5)  # Rate limiting
                except Exception as e:
                    print(f"Error fetching publication: {e}")
                    continue

            return publications
        except Exception as e:
            print(f"Error getting publications: {e}")
            return []

    def get_coauthors(self, author_name: str) -> List[Dict]:
        """Get list of coauthors for an author"""
        try:
            search_query = scholarly.search_author(author_name)
            author = next(search_query, None)

            if not author:
                return []

            author_filled = scholarly.fill(author)
            coauthors = author_filled.get('coauthors', [])

            return [{"name": co.get('name'), "affiliation": co.get('affiliation')}
                    for co in coauthors]
        except Exception as e:
            print(f"Error getting coauthors: {e}")
            return []

    def _format_scholar_author(self, author: Dict) -> Dict:
        """Format Google Scholar author data"""
        return {
            "name": author.get('name'),
            "affiliation": author.get('affiliation'),
            "email": author.get('email'),
            "interests": author.get('interests', []),
            "citedby": author.get('citedby', 0),
            "hindex": author.get('hindex', 0),
            "i10index": author.get('i10index', 0),
            "homepage": author.get('homepage'),
            "source": "google_scholar"
        }

    def _format_publication(self, pub: Dict) -> Dict:
        """Format publication data"""
        return {
            "title": pub.get('bib', {}).get('title'),
            "authors": pub.get('bib', {}).get('author', '').split(' and '),
            "year": pub.get('bib', {}).get('pub_year'),
            "venue": pub.get('bib', {}).get('venue'),
            "citations": pub.get('num_citations', 0),
            "abstract": pub.get('bib', {}).get('abstract'),
            "url": pub.get('pub_url'),
            "source": "google_scholar"
        }

    # Semantic Scholar methods
    def search_paper_semantic_scholar(self, query: str, limit: int = 10) -> List[Dict]:
        """Search papers on Semantic Scholar"""
        try:
            url = f"{self.semantic_scholar_base}/paper/search"
            params = {
                "query": query,
                "limit": limit,
                "fields": "title,authors,year,citationCount,abstract,venue,externalIds"
            }

            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()

            data = response.json()
            return [self._format_semantic_scholar_paper(paper)
                    for paper in data.get('data', [])]
        except Exception as e:
            print(f"Error searching Semantic Scholar: {e}")
            return []

    def get_paper_details(self, paper_id: str) -> Optional[Dict]:
        """Get detailed paper information from Semantic Scholar"""
        try:
            url = f"{self.semantic_scholar_base}/paper/{paper_id}"
            params = {
                "fields": "title,authors,year,citationCount,abstract,venue,externalIds,citations,references"
            }

            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()

            return self._format_semantic_scholar_paper(response.json())
        except Exception as e:
            print(f"Error getting paper details: {e}")
            return None

    def get_author_details_semantic_scholar(self, author_id: str) -> Optional[Dict]:
        """Get author details from Semantic Scholar"""
        try:
            url = f"{self.semantic_scholar_base}/author/{author_id}"
            params = {
                "fields": "name,affiliations,hIndex,citationCount,paperCount,papers"
            }

            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()

            author = response.json()
            return {
                "name": author.get('name'),
                "affiliations": [aff for aff in author.get('affiliations', [])],
                "hindex": author.get('hIndex', 0),
                "citation_count": author.get('citationCount', 0),
                "paper_count": author.get('paperCount', 0),
                "source": "semantic_scholar"
            }
        except Exception as e:
            print(f"Error getting author details: {e}")
            return None

    def _format_semantic_scholar_paper(self, paper: Dict) -> Dict:
        """Format Semantic Scholar paper data"""
        authors = paper.get('authors', [])

        return {
            "title": paper.get('title'),
            "authors": [a.get('name') for a in authors],
            "author_ids": [a.get('authorId') for a in authors],
            "year": paper.get('year'),
            "venue": paper.get('venue'),
            "citations": paper.get('citationCount', 0),
            "abstract": paper.get('abstract'),
            "paper_id": paper.get('paperId'),
            "doi": paper.get('externalIds', {}).get('DOI'),
            "source": "semantic_scholar"
        }

    # Citation analysis
    def analyze_research_impact(self, author_name: str) -> Dict:
        """Comprehensive research impact analysis"""
        # Get Google Scholar data
        scholar_data = self.search_author(author_name)

        # Get publications
        publications = self.get_author_publications(author_name, max_pubs=20)

        if not scholar_data:
            return {
                "error": "Author not found",
                "publications": []
            }

        # Calculate metrics
        total_citations = scholar_data.get('citedby', 0)
        h_index = scholar_data.get('hindex', 0)
        i10_index = scholar_data.get('i10index', 0)

        # Top publications by citations
        top_pubs = sorted(publications, key=lambda x: x.get('citations', 0), reverse=True)[:10]

        # Recent publications (last 5 years)
        current_year = 2025
        recent_pubs = [p for p in publications
                      if p.get('year') and int(p['year']) >= current_year - 5]

        return {
            "author_name": author_name,
            "affiliation": scholar_data.get('affiliation'),
            "metrics": {
                "total_citations": total_citations,
                "h_index": h_index,
                "i10_index": i10_index,
                "total_publications": len(publications),
                "recent_publications": len(recent_pubs)
            },
            "top_publications": top_pubs,
            "recent_publications": recent_pubs,
            "interests": scholar_data.get('interests', [])
        }

    def find_potential_referees(self, author_name: str, publications: List[Dict]) -> List[Dict]:
        """
        Find potential referees based on coauthors and citers

        Args:
            author_name: The applicant's name
            publications: List of publication titles to analyze

        Returns:
            List of potential referees with relevance scores
        """
        referees = {}

        # Get coauthors
        coauthors = self.get_coauthors(author_name)
        for coauthor in coauthors:
            name = coauthor.get('name')
            if name and name.lower() != author_name.lower():
                referees[name] = {
                    "name": name,
                    "affiliation": coauthor.get('affiliation'),
                    "relationship": "coauthor",
                    "relevance_score": 0.8,
                    "shared_work": []
                }

        # Search for each publication and get citers
        for pub in publications[:5]:  # Limit to top 5 publications
            title = pub.get('title', '')
            if not title:
                continue

            try:
                # Search on Semantic Scholar
                papers = self.search_paper_semantic_scholar(title, limit=1)
                if papers:
                    paper = papers[0]
                    paper_id = paper.get('paper_id')

                    if paper_id:
                        # Get citations
                        details = self.get_paper_details(paper_id)
                        if details and 'citations' in details:
                            for citation in details.get('citations', [])[:20]:
                                for author in citation.get('authors', []):
                                    author_name_citing = author.get('name')
                                    if author_name_citing and author_name_citing.lower() != author_name.lower():
                                        if author_name_citing not in referees:
                                            referees[author_name_citing] = {
                                                "name": author_name_citing,
                                                "relationship": "citer",
                                                "relevance_score": 0.6,
                                                "cited_papers": [title]
                                            }
                                        else:
                                            if 'cited_papers' not in referees[author_name_citing]:
                                                referees[author_name_citing]['cited_papers'] = []
                                            referees[author_name_citing]['cited_papers'].append(title)
                                            # Increase relevance if they cited multiple papers
                                            referees[author_name_citing]['relevance_score'] = min(0.95,
                                                referees[author_name_citing]['relevance_score'] + 0.1)

                time.sleep(1)  # Rate limiting

            except Exception as e:
                print(f"Error processing publication {title}: {e}")
                continue

        # Sort by relevance score
        referee_list = list(referees.values())
        referee_list.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        return referee_list[:20]  # Return top 20 potential referees


# Singleton instance
_scholar_client = None

def get_scholar_client() -> ScholarAPIClient:
    """Get or create ScholarAPI client"""
    global _scholar_client
    if _scholar_client is None:
        _scholar_client = ScholarAPIClient()
    return _scholar_client
