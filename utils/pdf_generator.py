"""
PDF Generation utilities for exporting petition letters and documents
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from io import BytesIO
from datetime import datetime
from typing import List, Dict


class PetitionPDFGenerator:
    """Generate professional PDF documents for NIW petition"""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor='black',
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))

        # Section heading style
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor='black',
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))

        # Subsection heading style
        self.styles.add(ParagraphStyle(
            name='SubsectionHeading',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor='black',
            spaceAfter=6,
            spaceBefore=6,
            fontName='Helvetica-Bold'
        ))

        # Body style
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            fontName='Times-Roman'
        ))

    def generate_petition_letter_pdf(self, letter_content: str,
                                    applicant_name: str,
                                    output_path: str = None) -> BytesIO:
        """
        Generate PDF from petition letter text

        Args:
            letter_content: Full petition letter text
            applicant_name: Applicant's name for header
            output_path: Optional file path to save PDF

        Returns:
            BytesIO buffer with PDF content
        """
        buffer = BytesIO()

        # Create PDF document
        doc = SimpleDocTemplate(
            buffer if not output_path else output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )

        # Container for flowable objects
        story = []

        # Add title
        title = Paragraph(
            "PETITION FOR NATIONAL INTEREST WAIVER<br/>I-140 IMMIGRANT PETITION",
            self.styles['CustomTitle']
        )
        story.append(title)
        story.append(Spacer(1, 0.2 * inch))

        # Add petitioner info
        petitioner_info = Paragraph(
            f"<b>Petitioner:</b> {applicant_name}<br/>"
            f"<b>Date:</b> {datetime.now().strftime('%B %d, %Y')}<br/>"
            f"<b>Classification:</b> EB-2 National Interest Waiver",
            self.styles['CustomBody']
        )
        story.append(petitioner_info)
        story.append(Spacer(1, 0.3 * inch))

        # Parse and add letter content
        story.extend(self._parse_letter_content(letter_content))

        # Build PDF
        doc.build(story)

        if output_path:
            buffer.close()
            return None
        else:
            buffer.seek(0)
            return buffer

    def _parse_letter_content(self, content: str) -> List:
        """
        Parse letter content and convert to flowables

        Args:
            content: Letter text with markdown-like formatting

        Returns:
            List of flowable objects
        """
        flowables = []
        paragraphs = content.split('\n\n')

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # Check if it's a section heading (starts with Roman numerals or ##)
            if para.startswith('I. ') or para.startswith('II. ') or \
               para.startswith('III. ') or para.startswith('IV. ') or \
               para.startswith('V. ') or para.startswith('VI. '):
                flowables.append(Paragraph(para, self.styles['SectionHeading']))
                flowables.append(Spacer(1, 0.1 * inch))

            # Check for subsection (A., 1., etc.)
            elif para[0:2] in ['A.', 'B.', 'C.', '1.', '2.', '3.']:
                flowables.append(Paragraph(para, self.styles['SubsectionHeading']))

            # Regular paragraph
            else:
                # Replace markdown bold
                para = para.replace('**', '<b>').replace('**', '</b>')
                para = para.replace('*', '<i>').replace('*', '</i>')

                flowables.append(Paragraph(para, self.styles['CustomBody']))

        return flowables

    def generate_exhibit_list_pdf(self, exhibits: List[Dict],
                                 output_path: str = None) -> BytesIO:
        """
        Generate PDF of exhibit list

        Args:
            exhibits: List of exhibit dicts with 'letter' and 'description'
            output_path: Optional file path to save PDF

        Returns:
            BytesIO buffer with PDF content
        """
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer if not output_path else output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )

        story = []

        # Title
        title = Paragraph("EXHIBIT LIST", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 0.3 * inch))

        # Exhibits
        for exhibit in exhibits:
            letter = exhibit.get('letter', 'A')
            description = exhibit.get('description', '')

            exhibit_text = f"<b>Exhibit {letter}:</b> {description}"
            story.append(Paragraph(exhibit_text, self.styles['CustomBody']))
            story.append(Spacer(1, 0.1 * inch))

        doc.build(story)

        if output_path:
            buffer.close()
            return None
        else:
            buffer.seek(0)
            return buffer

    def generate_cover_letter_pdf(self, cover_letter_text: str,
                                 output_path: str = None) -> BytesIO:
        """
        Generate PDF of cover letter

        Args:
            cover_letter_text: Cover letter content
            output_path: Optional file path

        Returns:
            BytesIO buffer
        """
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer if not output_path else output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )

        story = []

        # Parse paragraphs
        paragraphs = cover_letter_text.split('\n\n')
        for para in paragraphs:
            para = para.strip()
            if para:
                story.append(Paragraph(para, self.styles['CustomBody']))
                story.append(Spacer(1, 0.15 * inch))

        doc.build(story)

        if output_path:
            buffer.close()
            return None
        else:
            buffer.seek(0)
            return buffer


def export_petition_package(petition_letter: str,
                           cover_letter: str,
                           exhibits: List[Dict],
                           applicant_name: str,
                           output_dir: str):
    """
    Export complete petition package as multiple PDFs

    Args:
        petition_letter: Petition letter content
        cover_letter: Cover letter content
        exhibits: List of exhibits
        applicant_name: Applicant's name
        output_dir: Directory to save files

    Returns:
        List of generated file paths
    """
    from pathlib import Path

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    generator = PetitionPDFGenerator()
    generated_files = []

    # Generate petition letter
    petition_path = output_path / "petition_letter.pdf"
    generator.generate_petition_letter_pdf(
        petition_letter,
        applicant_name,
        str(petition_path)
    )
    generated_files.append(str(petition_path))

    # Generate cover letter
    cover_path = output_path / "cover_letter.pdf"
    generator.generate_cover_letter_pdf(cover_letter, str(cover_path))
    generated_files.append(str(cover_path))

    # Generate exhibit list
    exhibit_path = output_path / "exhibit_list.pdf"
    generator.generate_exhibit_list_pdf(exhibits, str(exhibit_path))
    generated_files.append(str(exhibit_path))

    return generated_files
