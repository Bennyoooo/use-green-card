"""
Document parsing utilities for CV, publications, and other documents
"""
import re
from pathlib import Path
from typing import Dict, List, Optional
import PyPDF2
import pdfplumber
from docx import Document
import json

class DocumentParser:
    """Base class for document parsing"""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF using multiple methods"""
        text = ""

        # Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"pdfplumber failed: {e}, trying PyPDF2")

            # Fallback to PyPDF2
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e:
                print(f"PyPDF2 also failed: {e}")

        return text.strip()

    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from Word document"""
        doc = Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()

    @staticmethod
    def extract_text(file_path: str) -> str:
        """Auto-detect file type and extract text"""
        path = Path(file_path)
        extension = path.suffix.lower()

        if extension == '.pdf':
            return DocumentParser.extract_text_from_pdf(file_path)
        elif extension in ['.docx', '.doc']:
            return DocumentParser.extract_text_from_docx(file_path)
        elif extension == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file type: {extension}")


class CVParser(DocumentParser):
    """Parser for CV/Resume documents"""

    SECTION_KEYWORDS = {
        'education': ['education', 'academic background', 'qualifications'],
        'experience': ['experience', 'employment', 'work history', 'professional experience'],
        'publications': ['publications', 'research output', 'papers'],
        'skills': ['skills', 'expertise', 'technical skills'],
        'awards': ['awards', 'honors', 'achievements'],
        'patents': ['patents', 'intellectual property'],
    }

    def parse_cv(self, file_path: str) -> Dict:
        """Parse CV and extract structured information"""
        text = self.extract_text(file_path)

        return {
            "raw_text": text,
            "sections": self._identify_sections(text),
            "contact_info": self._extract_contact_info(text),
            "education": self._extract_education(text),
            "experience": self._extract_experience(text),
            "publications": self._extract_publications(text),
            "skills": self._extract_skills(text),
        }

    def _identify_sections(self, text: str) -> Dict[str, str]:
        """Identify and extract different sections of CV"""
        sections = {}
        lines = text.split('\n')

        current_section = None
        section_content = []

        for line in lines:
            line_lower = line.lower().strip()

            # Check if line is a section header
            matched_section = None
            for section_name, keywords in self.SECTION_KEYWORDS.items():
                if any(keyword in line_lower for keyword in keywords):
                    matched_section = section_name
                    break

            if matched_section:
                # Save previous section
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)

                # Start new section
                current_section = matched_section
                section_content = []
            elif current_section:
                section_content.append(line)

        # Save last section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)

        return sections

    def _extract_contact_info(self, text: str) -> Dict:
        """Extract contact information"""
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)

        # Phone pattern
        phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
        phones = re.findall(phone_pattern, text)

        return {
            "emails": emails,
            "phones": phones[:2] if phones else [],  # Limit to first 2 matches
        }

    def _extract_education(self, text: str) -> List[Dict]:
        """Extract education information"""
        education = []

        # Common degree patterns
        degree_patterns = [
            r'(Ph\.?D\.?|Doctor of Philosophy|Doctorate)',
            r'(M\.?S\.?|M\.?Sc\.?|Master of Science)',
            r'(M\.?A\.?|Master of Arts)',
            r'(B\.?S\.?|B\.?Sc\.?|Bachelor of Science)',
            r'(B\.?A\.?|Bachelor of Arts)',
        ]

        for pattern in degree_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Get context around the match (100 chars before and after)
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end]

                # Try to extract year
                year_pattern = r'(19|20)\d{2}'
                years = re.findall(year_pattern, context)

                education.append({
                    "degree": match.group(),
                    "context": context.strip(),
                    "year": years[-1] if years else None  # Use latest year
                })

        return education

    def _extract_experience(self, text: str) -> List[Dict]:
        """Extract work experience (basic implementation)"""
        experiences = []

        # Look for date ranges (e.g., "2020-2023", "Jan 2020 - Present")
        date_range_pattern = r'(\d{4}\s*[-–]\s*(?:\d{4}|Present|Current))'
        matches = re.finditer(date_range_pattern, text, re.IGNORECASE)

        for match in matches:
            start = max(0, match.start() - 200)
            end = min(len(text), match.end() + 200)
            context = text[start:end]

            experiences.append({
                "date_range": match.group(),
                "context": context.strip()
            })

        return experiences[:10]  # Limit to 10 most recent

    def _extract_publications(self, text: str) -> List[str]:
        """Extract publications (basic implementation)"""
        publications = []

        # Look for common publication patterns
        # Pattern: Authors. "Title." Journal/Conference, Year.
        pub_pattern = r'[A-Z][^.!?]*?\.\s*["\'].*?["\'].*?(?:19|20)\d{2}'

        matches = re.finditer(pub_pattern, text)
        for match in matches:
            publications.append(match.group().strip())

        return publications

    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills"""
        # This is a placeholder - in production, you'd use NER or LLM
        skills = []

        # Common technical skill keywords
        skill_keywords = [
            'python', 'java', 'javascript', 'machine learning', 'deep learning',
            'data analysis', 'statistics', 'research', 'project management'
        ]

        text_lower = text.lower()
        for skill in skill_keywords:
            if skill in text_lower:
                skills.append(skill.title())

        return list(set(skills))


class PublicationParser(DocumentParser):
    """Parser for academic publications"""

    def parse_publication(self, file_path: str) -> Dict:
        """Parse publication and extract metadata"""
        text = self.extract_text(file_path)

        return {
            "raw_text": text,
            "title": self._extract_title(text),
            "authors": self._extract_authors(text),
            "abstract": self._extract_abstract(text),
            "year": self._extract_year(text),
            "keywords": self._extract_keywords(text),
        }

    def _extract_title(self, text: str) -> str:
        """Extract paper title (usually first few lines)"""
        lines = text.split('\n')
        # Title is often in first 5 lines, longest line
        potential_titles = [line.strip() for line in lines[:5] if len(line.strip()) > 20]
        if potential_titles:
            return max(potential_titles, key=len)
        return ""

    def _extract_authors(self, text: str) -> List[str]:
        """Extract author names"""
        # Look for patterns like "Name1, Name2, and Name3"
        # This is simplified - production would use better NER
        lines = text.split('\n')[:10]  # Usually in first 10 lines

        authors = []
        for line in lines:
            # Pattern: Firstname Lastname
            name_pattern = r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b'
            names = re.findall(name_pattern, line)
            if len(names) >= 2:  # Likely author line if multiple names
                authors.extend(names)

        return authors[:10]  # Limit to first 10 authors

    def _extract_abstract(self, text: str) -> str:
        """Extract abstract section"""
        # Look for "Abstract" keyword
        abstract_pattern = r'abstract\s*:?\s*\n(.*?)(?:\n\s*\n|\nIntroduction|\n1\.)'
        match = re.search(abstract_pattern, text, re.IGNORECASE | re.DOTALL)

        if match:
            return match.group(1).strip()
        return ""

    def _extract_year(self, text: str) -> Optional[str]:
        """Extract publication year"""
        year_pattern = r'\b(19|20)\d{2}\b'
        years = re.findall(year_pattern, text[:1000])  # Look in first 1000 chars
        return years[0] if years else None

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords section"""
        keywords_pattern = r'keywords?\s*:?\s*\n?(.*?)(?:\n\s*\n|\n[A-Z])'
        match = re.search(keywords_pattern, text, re.IGNORECASE | re.DOTALL)

        if match:
            keywords_text = match.group(1)
            # Split by common delimiters
            keywords = re.split(r'[;,\n]', keywords_text)
            return [k.strip() for k in keywords if k.strip()]

        return []


def parse_document(file_path: str, document_type: str) -> Dict:
    """
    Main entry point for document parsing

    Args:
        file_path: Path to the document
        document_type: Type of document ('cv', 'publication', 'general')

    Returns:
        Parsed document data
    """
    if document_type == 'cv':
        parser = CVParser()
        return parser.parse_cv(file_path)
    elif document_type == 'publication':
        parser = PublicationParser()
        return parser.parse_publication(file_path)
    else:
        # Generic text extraction
        parser = DocumentParser()
        return {
            "raw_text": parser.extract_text(file_path),
            "document_type": document_type
        }
