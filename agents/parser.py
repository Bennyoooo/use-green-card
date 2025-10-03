"""
Document Parser Agent - Enhanced parsing using LLM
"""
from typing import Dict, List
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import config


class DocumentParserAgent:
    """LLM-powered document parser for extracting structured information"""

    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.GPT4_MODEL,
            temperature=config.PARSER_TEMPERATURE,
            openai_api_key=config.OPENAI_API_KEY
        )

    def parse_cv_with_llm(self, raw_text: str, basic_parse: Dict) -> Dict:
        """
        Enhance basic CV parsing with LLM extraction

        Args:
            raw_text: Raw text from CV
            basic_parse: Initial parsing results from regex-based parser

        Returns:
            Enhanced structured data
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at parsing CVs and extracting structured information.
Your task is to analyze the CV text and extract key information in a structured JSON format.

Focus on:
1. Education (degrees, institutions, years, fields of study)
2. Work Experience (positions, organizations, dates, key responsibilities)
3. Research Areas and Expertise
4. Publications (if mentioned)
5. Awards and Honors
6. Technical Skills
7. Professional Achievements

Return ONLY valid JSON, no additional text."""),
            ("user", """CV Text:
{cv_text}

Extract structured information and return as JSON with these fields:
- name
- current_position
- current_institution
- education (list of degrees with institution, year, field)
- experience (list of positions with organization, dates, description)
- research_areas (list)
- key_achievements (list)
- awards (list)
- skills (list)
- summary (brief 2-3 sentence professional summary)""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"cv_text": raw_text[:8000]})  # Limit to avoid token limits

        try:
            import json
            enhanced_data = json.loads(result.content)

            # Merge with basic parse
            return {
                **basic_parse,
                "llm_enhanced": enhanced_data
            }
        except json.JSONDecodeError:
            print("LLM returned invalid JSON, using basic parse only")
            return basic_parse

    def extract_achievements_for_niw(self, cv_data: Dict) -> List[Dict]:
        """
        Extract specific achievements relevant to NIW criteria

        Returns list of achievements mapped to NIW prongs:
        - Prong 1: Substantial merit and national importance
        - Prong 2: Well-positioned to advance the endeavor
        - Prong 3: Beneficial to waive job offer requirement
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert in US NIW (National Interest Waiver) immigration petitions.
Analyze the CV and extract achievements that support the three NIW prongs:

Prong 1: Substantial Merit and National Importance
- Impact on important fields (health, technology, science, etc.)
- Significance of research or work
- Potential national/global impact

Prong 2: Well-Positioned to Advance the Endeavor
- Educational credentials
- Track record of success
- Publications, citations, awards
- Expert recognition
- Leadership roles

Prong 3: Beneficial to Waive Job Offer
- Unique expertise
- Work of national scope
- Ability to serve national interest independently

Return JSON array with achievements, each having:
- achievement: description
- niw_prong: 1, 2, or 3
- evidence_type: publication, award, patent, position, etc.
- strength: high, medium, low"""),
            ("user", "CV Data:\n{cv_data}\n\nExtract NIW-relevant achievements:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"cv_data": str(cv_data)[:6000]})

        try:
            import json
            achievements = json.loads(result.content)
            return achievements if isinstance(achievements, list) else []
        except json.JSONDecodeError:
            return []

    def parse_publication_metadata(self, publication_text: str) -> Dict:
        """Extract metadata from a publication"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Extract publication metadata from the given text.
Return JSON with: title, authors (list), year, venue, abstract, keywords (list), citation_count (if mentioned)"""),
            ("user", "Publication text:\n{text}\n\nExtract metadata as JSON:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"text": publication_text[:4000]})

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {}

    def categorize_document(self, text: str) -> str:
        """
        Automatically categorize document type

        Returns: cv, publication, recommendation_letter, job_description, or other
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Analyze the document and categorize it as one of:
- cv: Curriculum vitae or resume
- publication: Academic paper or article
- recommendation_letter: Letter of recommendation
- job_description: Job posting or description
- patent: Patent document
- other: None of the above

Return ONLY the category name, nothing else."""),
            ("user", "Document text:\n{text}\n\nCategory:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"text": text[:2000]})

        return result.content.strip().lower()
