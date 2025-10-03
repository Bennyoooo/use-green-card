"""
Legal Writing Agent - Generate petition letters and legal documents
"""
from typing import Dict, List, Optional
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate
import config


class LegalWritingAgent:
    """Generate formal legal documents for NIW petition"""

    def __init__(self):
        self.llm = ChatAnthropic(
            model=config.CLAUDE_MODEL,
            temperature=config.LEGAL_TEMPERATURE,
            anthropic_api_key=config.ANTHROPIC_API_KEY,
            max_tokens=16000  # Allow longer documents
        )

    def generate_petition_letter(self, arguments: Dict, evidence: List[Dict],
                                 applicant_info: Dict) -> str:
        """
        Generate complete NIW petition letter

        Args:
            arguments: NIW arguments for all three prongs
            evidence: List of evidence items with citations
            applicant_info: Applicant's basic information

        Returns:
            Complete petition letter text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert immigration attorney drafting an I-140 National Interest Waiver petition letter.

**Format and Structure:**

I. INTRODUCTION
   - Introduce the petitioner
   - Brief overview of qualifications
   - Statement of purpose (seeking NIW)

II. BACKGROUND AND QUALIFICATIONS
   - Educational credentials
   - Professional experience
   - Current position and responsibilities
   - Areas of expertise

III. PRONG 1: SUBSTANTIAL MERIT AND NATIONAL IMPORTANCE
   - Detailed argument with evidence
   - Explain the field's importance to US
   - Demonstrate significance of petitioner's work
   - Reference specific achievements

IV. PRONG 2: WELL-POSITIONED TO ADVANCE THE ENDEAVOR
   - Educational qualifications
   - Track record of success
   - Publications and citations
   - Awards and recognition
   - Expert endorsements
   - Leadership and influence

V. PRONG 3: ON BALANCE, BENEFICIAL TO WAIVE JOB OFFER REQUIREMENT
   - National scope of work
   - Ability to serve US interests independently
   - Impracticality of labor certification
   - Urgency of contributions

VI. CONCLUSION
   - Summary of key points
   - Restatement of request
   - Respectful closing

**Style Requirements:**
- Formal, professional legal writing
- Third-person perspective
- Use "the Petitioner" or "Dr./Mr./Ms. [Last Name]"
- Clear topic sentences
- Strong evidence-based arguments
- Appropriate legal citations where relevant
- Persuasive but factual tone
- Well-organized paragraphs

**Length:** Approximately 8-12 pages (2500-4000 words)

Use exhibit references like "[Exhibit A]" for evidence.
Number sections and subsections clearly."""),
            ("user", """Draft NIW petition letter for:

**Applicant Information:**
{applicant_info}

**NIW Arguments:**
{arguments}

**Supporting Evidence:**
{evidence}

Generate complete petition letter:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "applicant_info": str(applicant_info),
            "arguments": str(arguments),
            "evidence": str(evidence)[:3000]  # Limit evidence length
        })

        return result.content

    def generate_reference_letter_template(self, referee: Dict, applicant: Dict,
                                          relationship: str,
                                          shared_work: List[str]) -> str:
        """
        Generate template for reference letter

        Args:
            referee: Referee information
            applicant: Applicant information
            relationship: Relationship type (coauthor, mentor, etc.)
            shared_work: Shared publications or projects

        Returns:
            Reference letter template
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Generate a template for a recommendation/reference letter for an NIW petition.

**Structure:**
1. Letterhead (referee's institution)
2. Date
3. To: USCIS Officer
4. Re: Support for [Applicant Name]'s NIW Petition
5. Opening: Introduce referee's credentials and relationship to applicant
6. Body paragraphs:
   - How referee knows applicant
   - Applicant's qualifications and expertise
   - Specific achievements and contributions
   - Impact of applicant's work
   - Why applicant's work is important to US
   - Applicant's unique qualifications
7. Closing: Strong endorsement

**Tone:**
- Authoritative and credible
- Specific and detailed (not generic)
- Emphasize unique qualifications
- Professional and formal

**Key Elements to Include:**
- Referee's own credentials (to establish authority)
- Specific examples of applicant's work
- Comparison to peers ("top X%")
- National/international significance
- Future potential

Use [BRACKETS] for sections the referee should customize."""),
            ("user", """Create reference letter template for:

**Referee:**
{referee}

**Applicant:**
{applicant}

**Relationship:** {relationship}

**Shared Work:**
{shared_work}

Generate letter template:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "referee": str(referee),
            "applicant": str(applicant),
            "relationship": relationship,
            "shared_work": str(shared_work)
        })

        return result.content

    def generate_exhibit_list(self, evidence_items: List[Dict]) -> str:
        """
        Generate formatted exhibit list for petition

        Args:
            evidence_items: List of evidence items

        Returns:
            Formatted exhibit list
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Create a formal exhibit list for an NIW petition.

Format:
EXHIBIT LIST

Exhibit A: [Description]
Exhibit B: [Description]
...

**Categorize exhibits logically:**
- Educational credentials
- Professional licenses/certifications
- Publications
- Citation reports
- Awards and honors
- Reference letters
- Patents
- Media coverage
- Membership certificates

Be specific in descriptions (e.g., "Ph.D. Diploma from MIT, 2018" not just "Diploma")"""),
            ("user", "Evidence Items:\n{evidence}\n\nGenerate exhibit list:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"evidence": str(evidence_items)})

        return result.content

    def enhance_section(self, section_text: str, section_type: str) -> str:
        """
        Enhance a specific section of the petition

        Args:
            section_text: Current section text
            section_type: Type of section (introduction, prong_1, etc.)

        Returns:
            Enhanced section text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are editing a section of an NIW petition letter.
Enhance the writing to be more:
- Persuasive and compelling
- Specific and evidence-based
- Formally professional
- Logically structured
- Clear and concise

Maintain legal writing standards. Use third person. Preserve factual accuracy."""),
            ("user", "Section Type: {section_type}\n\nCurrent Text:\n{text}\n\nEnhanced Version:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "section_type": section_type,
            "text": section_text
        })

        return result.content

    def generate_cover_letter(self, applicant_info: Dict, petition_summary: str) -> str:
        """
        Generate cover letter for petition package

        Args:
            applicant_info: Applicant information
            petition_summary: Brief summary of petition

        Returns:
            Cover letter text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Generate a formal cover letter for an I-140 NIW petition submission to USCIS.

**Format:**
[Date]

U.S. Citizenship and Immigration Services
[Appropriate Service Center]

Re: I-140 Petition for Alien Worker
     National Interest Waiver Request
     Petitioner: [Name]
     Case Type: EB-2 National Interest Waiver

Dear USCIS Officer:

[Body - 2-3 paragraphs]:
1. Purpose of submission and what is enclosed
2. Brief overview of petitioner's qualifications
3. Summary of why NIW is warranted
4. List of enclosed documents

Respectfully submitted,

[Signature block]

**Tone:** Formal, respectful, professional"""),
            ("user", """Applicant: {applicant_info}
Petition Summary: {summary}

Generate cover letter:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "applicant_info": str(applicant_info),
            "summary": petition_summary
        })

        return result.content

    def check_letter_quality(self, letter_text: str) -> Dict:
        """
        Analyze petition letter quality and provide feedback

        Args:
            letter_text: Complete petition letter

        Returns:
            Dict with quality assessment and suggestions
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Analyze this NIW petition letter and provide quality assessment.

Evaluate:
1. Structure and organization
2. Argument strength for each prong
3. Use of evidence
4. Legal writing quality
5. Clarity and persuasiveness
6. Completeness

Return JSON:
{
  "overall_score": 1-10,
  "strengths": ["strength 1", ...],
  "weaknesses": ["weakness 1", ...],
  "suggestions": ["suggestion 1", ...],
  "missing_elements": ["element 1", ...]
}"""),
            ("user", "Petition Letter:\n{letter}\n\nQuality Assessment:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"letter": letter_text[:8000]})  # Sample if too long

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "overall_score": 7,
                "feedback": result.content
            }
