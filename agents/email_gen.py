"""
Email Personalization Agent - Generate personalized referee outreach emails
"""
from typing import Dict, List, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import config


class EmailPersonalizationAgent:
    """Generate personalized emails for referee outreach"""

    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.GPT4_MODEL,
            temperature=config.EMAIL_TEMPERATURE,
            openai_api_key=config.OPENAI_API_KEY
        )

    def generate_referee_request_email(self, referee: Dict, applicant: Dict,
                                      relationship: str,
                                      shared_work: List[str] = None) -> Dict:
        """
        Generate personalized email requesting reference letter

        Args:
            referee: Referee information
            applicant: Applicant information
            relationship: Type of relationship (coauthor, citer, mentor, etc.)
            shared_work: List of shared publications or collaborations

        Returns:
            Dict with subject and body
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are helping draft a professional, personalized email requesting a
reference letter for an NIW (National Interest Waiver) immigration petition.

**Guidelines:**
- Professional but warm tone
- Personalize based on relationship and shared work
- Be specific about the request
- Keep it concise (200-300 words)
- Express genuine appreciation
- Make it easy for them to say yes or no
- Mention you'll provide all necessary materials

**Structure:**
1. Greeting
2. Personal connection/reminder of relationship
3. Brief context of your situation
4. The ask (reference letter for NIW)
5. What's needed (1-2 page letter, specific focus areas)
6. Offer to provide materials (CV, draft, etc.)
7. Acknowledge their time
8. Closing

**Tone:** Professional, respectful, appreciative, not presumptuous

Return JSON with "subject" and "body" fields."""),
            ("user", """Generate email for:

**Referee:**
Name: {referee_name}
Affiliation: {referee_affiliation}
Relationship: {relationship}

**Applicant:**
Name: {applicant_name}
Current Position: {applicant_position}

**Shared Work:**
{shared_work}

Generate personalized email:""")
        ])

        shared_work_text = "\n".join(shared_work) if shared_work else "None documented"

        chain = prompt | self.llm
        result = chain.invoke({
            "referee_name": referee.get('name', 'Dr. [Name]'),
            "referee_affiliation": referee.get('affiliation', '[Institution]'),
            "relationship": relationship,
            "applicant_name": applicant.get('full_name', '[Your Name]'),
            "applicant_position": applicant.get('current_position', '[Position]'),
            "shared_work": shared_work_text
        })

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            # Fallback parsing
            lines = result.content.split('\n')
            subject = lines[0].replace('Subject:', '').strip() if lines else "Request for Reference Letter - NIW Petition"
            body = '\n'.join(lines[1:]).strip() if len(lines) > 1 else result.content

            return {
                "subject": subject,
                "body": body
            }

    def generate_follow_up_email(self, original_email: str,
                                days_since: int) -> Dict:
        """
        Generate polite follow-up email

        Args:
            original_email: Original email text
            days_since: Days since original email

        Returns:
            Dict with subject and body
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Generate a polite follow-up email for a reference letter request.

**Guidelines:**
- Brief and respectful
- Acknowledge they may be busy
- Gentle reminder
- Offer to answer questions
- Provide deadline context if approaching
- Keep it short (100-150 words)

**Tone:** Understanding, patient, appreciative

Return JSON with "subject" and "body"."""),
            ("user", """Original email:
{original_email}

Days since sent: {days_since}

Generate follow-up:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "original_email": original_email[:1000],
            "days_since": days_since
        })

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "subject": "Following up - Reference Letter Request",
                "body": result.content
            }

    def generate_thank_you_email(self, referee_name: str) -> Dict:
        """
        Generate thank you email after receiving reference letter

        Args:
            referee_name: Referee's name

        Returns:
            Dict with subject and body
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Generate a warm, professional thank you email for someone who wrote
a reference letter.

**Guidelines:**
- Express genuine gratitude
- Acknowledge the time and effort
- Brief mention of how it helps
- Offer to update them on outcome
- Keep it concise (100-150 words)

**Tone:** Grateful, warm, professional

Return JSON with "subject" and "body"."""),
            ("user", "Referee: {referee_name}\n\nGenerate thank you email:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({"referee_name": referee_name})

        try:
            import json
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "subject": "Thank You",
                "body": result.content
            }

    def generate_letter_guidelines_email(self, referee: Dict,
                                        applicant: Dict,
                                        key_points: List[str]) -> str:
        """
        Generate email with guidelines for writing the reference letter

        Args:
            referee: Referee information
            applicant: Applicant information
            key_points: Key points to emphasize in letter

        Returns:
            Email body with letter-writing guidelines
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Generate helpful guidelines to send to a referee who has agreed to write
a reference letter for an NIW petition.

**Include:**
1. Brief explanation of NIW and what the letter should address
2. Suggested structure
3. Key points to emphasize (personalized to their relationship)
4. Length guidance (1-2 pages)
5. Tone (authoritative, specific)
6. Deadline
7. Submission instructions

**Tone:** Helpful, informative, not dictating

Make it easy for them to write a strong letter without being prescriptive."""),
            ("user", """Referee: {referee_name}
Relationship: {relationship}

Applicant: {applicant_name}

Key Points to Emphasize:
{key_points}

Generate guidelines email:""")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "referee_name": referee.get('name'),
            "relationship": referee.get('relationship'),
            "applicant_name": applicant.get('full_name'),
            "key_points": "\n".join(key_points) if key_points else "General qualifications"
        })

        return result.content

    def personalize_template(self, template: str, variables: Dict) -> str:
        """
        Personalize an email template with specific variables

        Args:
            template: Email template with placeholders
            variables: Dict of variable values

        Returns:
            Personalized email
        """
        # Simple string substitution
        personalized = template
        for key, value in variables.items():
            placeholder = f"{{{key}}}"
            personalized = personalized.replace(placeholder, str(value))

        return personalized

    def improve_email_draft(self, draft: str, improvement_areas: List[str] = None) -> str:
        """
        Improve an email draft

        Args:
            draft: Current email draft
            improvement_areas: Specific areas to improve (tone, clarity, etc.)

        Returns:
            Improved email
        """
        areas = improvement_areas or ["clarity", "professionalism", "conciseness"]

        prompt = ChatPromptTemplate.from_messages([
            ("system", """Improve this email draft focusing on:
{areas}

Maintain the core message and intent.
Return only the improved email, no explanation."""),
            ("user", "Draft:\n{draft}\n\nImproved version:")
        ])

        chain = prompt | self.llm
        result = chain.invoke({
            "draft": draft,
            "areas": ", ".join(areas)
        })

        return result.content
