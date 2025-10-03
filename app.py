"""
NIW Application Streamlit Frontend
Main application entry point
"""
import streamlit as st
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import config
from database import get_db
from utils.knowledge_base import get_knowledge_base
from agents import (
    DocumentParserAgent,
    ImpactNarrativeAgent,
    LegalWritingAgent,
    RefereeDiscoveryAgent,
    EmailPersonalizationAgent
)

# Page configuration
st.set_page_config(
    page_title="NIW Application Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'user' not in st.session_state:
    st.session_state.user = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'home'


def init_db():
    """Initialize database connection"""
    try:
        db = get_db()
        return db
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        st.info("Please configure Supabase credentials in .env file")
        return None


def main():
    """Main application"""

    # Sidebar navigation
    with st.sidebar:
        st.title("📄 NIW Assistant")

        # User login/setup
        if st.session_state.user is None:
            with st.form("user_form"):
                st.subheader("Get Started")
                email = st.text_input("Email")
                full_name = st.text_input("Full Name")

                if st.form_submit_button("Continue"):
                    if email and full_name:
                        try:
                            db = init_db()
                            if db:
                                user = db.get_or_create_user(email, full_name)
                                st.session_state.user = user
                                st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            user = st.session_state.user
            st.success(f"Welcome, {user.get('full_name')}!")

            # Navigation
            st.subheader("Navigation")

            pages = {
                'Home': 'home',
                'Upload Documents': 'upload',
                'Profile & CV': 'profile',
                'Generate Petition': 'petition',
                'Find Referees': 'referees',
                'Export': 'export'
            }

            for page_name, page_id in pages.items():
                if st.button(page_name, key=f"nav_{page_id}",
                           use_container_width=True):
                    st.session_state.current_page = page_id
                    st.rerun()

            st.divider()

            if st.button("Logout"):
                st.session_state.user = None
                st.session_state.current_page = 'home'
                st.rerun()

    # Main content area
    if st.session_state.user is None:
        show_landing_page()
    else:
        page = st.session_state.current_page

        if page == 'home':
            show_dashboard()
        elif page == 'upload':
            show_upload_page()
        elif page == 'profile':
            show_profile_page()
        elif page == 'petition':
            show_petition_page()
        elif page == 'referees':
            show_referees_page()
        elif page == 'export':
            show_export_page()


def show_landing_page():
    """Landing page for non-authenticated users"""
    st.title("🎓 NIW Application Assistant")

    st.markdown("""
    ### Streamline Your National Interest Waiver Petition

    This AI-powered assistant helps you prepare a comprehensive NIW (National Interest Waiver)
    petition by:

    ✅ **Parsing your CV and documents** - Extract key achievements automatically

    ✅ **Generating compelling arguments** - Create persuasive narratives for all 3 NIW prongs

    ✅ **Finding potential referees** - Discover coauthors, citers, and independent experts

    ✅ **Drafting petition letters** - Professional legal writing powered by AI

    ✅ **Managing evidence** - Organize and cite supporting documents

    ✅ **Exporting complete packages** - Generate PDFs ready for submission

    ---

    👈 **Get started by entering your email in the sidebar**
    """)


def show_dashboard():
    """Main dashboard"""
    st.title("📊 Dashboard")

    user_id = st.session_state.user['id']
    db = get_db()

    # Get user profile
    profile = db.get_user_profile(user_id)

    # Progress tracking
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        docs = db.get_user_documents(user_id)
        st.metric("Documents Uploaded", len(docs))

    with col2:
        evidence = db.get_user_evidence(user_id)
        st.metric("Evidence Items", len(evidence))

    with col3:
        referees = db.get_user_referees(user_id)
        st.metric("Potential Referees", len(referees))

    with col4:
        if profile:
            progress = profile.get('progress_percentage', 0)
            st.metric("Completion", f"{progress:.0f}%")
        else:
            st.metric("Completion", "0%")

    st.divider()

    # Quick actions
    st.subheader("Quick Actions")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📤 Upload Documents", use_container_width=True):
            st.session_state.current_page = 'upload'
            st.rerun()

    with col2:
        if st.button("📝 Generate Petition", use_container_width=True):
            st.session_state.current_page = 'petition'
            st.rerun()

    with col3:
        if st.button("👥 Find Referees", use_container_width=True):
            st.session_state.current_page = 'referees'
            st.rerun()

    # Recent activity
    st.divider()
    st.subheader("Recent Documents")

    if docs:
        for doc in docs[:5]:
            with st.expander(f"📄 {doc['file_name']}"):
                st.write(f"**Type:** {doc['document_type']}")
                st.write(f"**Uploaded:** {doc['upload_date']}")
                st.write(f"**Status:** {doc['status']}")
    else:
        st.info("No documents uploaded yet. Start by uploading your CV!")


def show_upload_page():
    """Document upload page"""
    from utils.document_processing import parse_document
    from agents.parser import DocumentParserAgent

    st.title("📤 Upload Documents")

    user_id = st.session_state.user['id']
    db = get_db()
    kb = get_knowledge_base()

    st.markdown("""
    Upload your documents to build your NIW case. Supported documents:
    - **CV/Resume** - Your curriculum vitae
    - **Publications** - Academic papers, articles
    - **Awards** - Certificates, honors
    - **Patents** - Patent documents
    - **Other** - Any supporting documentation
    """)

    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'docx', 'doc', 'txt'],
        help="Upload PDF, Word, or text documents"
    )

    document_type = st.selectbox(
        "Document Type",
        ['cv', 'publication', 'award', 'patent', 'job_description', 'other']
    )

    if uploaded_file and st.button("Process Document"):
        with st.spinner("Processing document..."):
            try:
                # Save file
                file_path = config.UPLOADS_DIR / uploaded_file.name
                with open(file_path, 'wb') as f:
                    f.write(uploaded_file.getbuffer())

                # Create database record
                doc = db.create_document(
                    user_id=user_id,
                    document_type=document_type,
                    file_name=uploaded_file.name,
                    file_path=str(file_path)
                )

                # Parse document
                parsed_data = parse_document(str(file_path), document_type)

                # Enhance with LLM if CV
                if document_type == 'cv':
                    parser_agent = DocumentParserAgent()
                    raw_text = parsed_data.get('raw_text', '')
                    parsed_data = parser_agent.parse_cv_with_llm(raw_text, parsed_data)

                # Update database with parsed data
                db.update_document(doc['id'], {
                    'parsed_data': parsed_data,
                    'status': 'parsed'
                })

                # Add to knowledge base
                raw_text = parsed_data.get('raw_text', '')
                if raw_text:
                    kb.add_document(
                        document_id=doc['id'],
                        text=raw_text,
                        metadata={
                            'document_type': document_type,
                            'user_id': user_id,
                            'file_name': uploaded_file.name
                        }
                    )

                st.success(f"✅ Document '{uploaded_file.name}' processed successfully!")

                # Show parsed data
                with st.expander("View Parsed Data"):
                    st.json(parsed_data)

            except Exception as e:
                st.error(f"Error processing document: {e}")

    # Show existing documents
    st.divider()
    st.subheader("Your Documents")

    docs = db.get_user_documents(user_id)

    if docs:
        for doc in docs:
            with st.expander(f"📄 {doc['file_name']}"):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**Type:** {doc['document_type']}")
                    st.write(f"**Status:** {doc['status']}")
                    st.write(f"**Uploaded:** {doc['upload_date']}")

                with col2:
                    if st.button("Delete", key=f"del_{doc['id']}"):
                        try:
                            # Delete from knowledge base
                            kb.delete_document(doc['id'])
                            # Delete from database
                            db.delete_document(doc['id'])
                            st.success("Document deleted")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error deleting document: {e}")

                if doc.get('parsed_data'):
                    st.divider()
                    if st.checkbox("View Parsed Data", key=f"view_{doc['id']}"):
                        st.json(doc['parsed_data'])
    else:
        st.info("No documents uploaded yet")


def show_profile_page():
    """User profile and CV summary page"""
    st.title("👤 Profile & CV Summary")

    user_id = st.session_state.user['id']
    db = get_db()

    profile = db.get_user_profile(user_id)

    # Profile form
    with st.form("profile_form"):
        st.subheader("Professional Profile")

        col1, col2 = st.columns(2)

        with col1:
            field = st.text_input(
                "Field of Expertise",
                value=profile.get('field_of_expertise', '') if profile else ''
            )
            position = st.text_input(
                "Current Position",
                value=profile.get('current_position', '') if profile else ''
            )

        with col2:
            nationality = st.text_input(
                "Nationality",
                value=profile.get('nationality', '') if profile else ''
            )

        research_interests = st.text_area(
            "Research Interests (one per line)",
            value='\n'.join(profile.get('research_interests', [])) if profile and profile.get('research_interests') else ''
        )

        if st.form_submit_button("Save Profile"):
            interests_list = [i.strip() for i in research_interests.split('\n') if i.strip()]

            db.update_user_profile(user_id, {
                'field_of_expertise': field,
                'current_position': position,
                'nationality': nationality,
                'research_interests': interests_list
            })

            st.success("Profile saved!")
            st.rerun()

    # Evidence summary
    st.divider()
    st.subheader("Evidence Summary")

    evidence = db.get_user_evidence(user_id)

    if evidence:
        # Group by category
        by_category = {}
        for item in evidence:
            cat = item.get('category', 'other')
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(item)

        for category, items in by_category.items():
            with st.expander(f"{category.title()} ({len(items)} items)"):
                for item in items:
                    st.write(f"**{item.get('title', 'Untitled')}**")
                    st.write(item.get('description', ''))
                    if item.get('niw_prong'):
                        st.caption(f"Relevant to Prong {item['niw_prong']}")
                    st.divider()
    else:
        st.info("No evidence items yet. Upload documents to extract evidence automatically.")


def show_petition_page():
    """Petition generation page"""
    from agents.narrative import ImpactNarrativeAgent
    from agents.legal_writer import LegalWritingAgent
    from utils.knowledge_base import EvidenceMatcher

    st.title("📝 Generate Petition Letter")

    user_id = st.session_state.user['id']
    db = get_db()
    kb = get_knowledge_base()

    profile = db.get_user_profile(user_id)
    evidence = db.get_user_evidence(user_id)

    if not profile or not evidence:
        st.warning("Please complete your profile and upload documents first!")
        return

    # Step 1: Generate NIW Arguments
    st.subheader("Step 1: Generate NIW Arguments")

    if st.button("Generate Arguments"):
        with st.spinner("Analyzing your profile and generating arguments..."):
            try:
                narrative_agent = ImpactNarrativeAgent()

                # Prepare data
                achievements = [
                    {
                        'title': e.get('title'),
                        'description': e.get('description'),
                        'category': e.get('category')
                    }
                    for e in evidence
                ]

                impact_data = {
                    'total_evidence': len(evidence),
                    'categories': list(set(e.get('category') for e in evidence))
                }

                # Generate arguments
                arguments = narrative_agent.generate_niw_arguments(
                    profile=profile,
                    achievements=achievements,
                    impact_data=impact_data
                )

                # Save to session state
                st.session_state.niw_arguments = arguments

                # Save to database
                db.update_user_profile(user_id, {
                    'niw_arguments': arguments
                })

                st.success("Arguments generated!")

            except Exception as e:
                st.error(f"Error generating arguments: {e}")

    # Show arguments if available
    if 'niw_arguments' in st.session_state or (profile and profile.get('niw_arguments')):
        arguments = st.session_state.get('niw_arguments') or profile.get('niw_arguments')

        st.divider()
        st.subheader("Generated Arguments")

        for prong in ['prong_1', 'prong_2', 'prong_3']:
            if prong in arguments:
                prong_data = arguments[prong]
                prong_num = prong.split('_')[1]

                with st.expander(f"Prong {prong_num}: {prong_data.get('title', '')}"):
                    st.write(prong_data.get('argument', ''))

                    if 'key_points' in prong_data:
                        st.write("**Key Points:**")
                        for point in prong_data.get('key_points', []):
                            st.write(f"- {point}")

        # Step 2: Generate Petition Letter
        st.divider()
        st.subheader("Step 2: Generate Petition Letter")

        if st.button("Generate Petition Letter"):
            with st.spinner("Drafting petition letter... This may take a minute..."):
                try:
                    legal_agent = LegalWritingAgent()
                    matcher = EvidenceMatcher(kb)

                    # Match evidence to arguments
                    matched_evidence = matcher.match_evidence_to_arguments(arguments)

                    # Generate letter
                    applicant_info = {
                        'name': st.session_state.user['full_name'],
                        'position': profile.get('current_position'),
                        'field': profile.get('field_of_expertise')
                    }

                    petition_letter = legal_agent.generate_petition_letter(
                        arguments=arguments,
                        evidence=evidence[:20],  # Limit evidence
                        applicant_info=applicant_info
                    )

                    # Save to database
                    db.save_generated_content(
                        user_id=user_id,
                        content_type='petition_letter',
                        content=petition_letter,
                        metadata={'word_count': len(petition_letter.split())}
                    )

                    st.session_state.petition_letter = petition_letter
                    st.success("Petition letter generated!")

                except Exception as e:
                    st.error(f"Error generating letter: {e}")

        # Show letter if available
        if 'petition_letter' in st.session_state:
            st.divider()
            st.subheader("Petition Letter")

            letter = st.session_state.petition_letter

            # Editable text area
            edited_letter = st.text_area(
                "Edit the letter below:",
                value=letter,
                height=600
            )

            if st.button("Save Edits"):
                st.session_state.petition_letter = edited_letter
                db.save_generated_content(
                    user_id=user_id,
                    content_type='petition_letter',
                    content=edited_letter,
                    metadata={'edited': True}
                )
                st.success("Letter saved!")


def show_referees_page():
    """Referee discovery and management page"""
    from agents.referee import RefereeDiscoveryAgent
    from agents.email_gen import EmailPersonalizationAgent

    st.title("👥 Find & Manage Referees")

    user_id = st.session_state.user['id']
    db = get_db()

    # Discovery section
    st.subheader("Discover Potential Referees")

    applicant_name = st.text_input("Your Full Name (as published)")

    if st.button("Find Referees"):
        with st.spinner("Searching for potential referees..."):
            try:
                referee_agent = RefereeDiscoveryAgent()

                # Get CV and publications
                docs = db.get_user_documents(user_id)
                cv_data = next((d.get('parsed_data') for d in docs if d['document_type'] == 'cv'), {})
                publications = [d.get('parsed_data') for d in docs if d['document_type'] == 'publication']

                # Discover referees
                referees = referee_agent.discover_referees(
                    applicant_name=applicant_name,
                    publications=publications,
                    cv_data=cv_data
                )

                # Save to database
                for ref in referees[:20]:  # Top 20
                    db.create_referee(
                        user_id=user_id,
                        name=ref.get('name'),
                        relationship=ref.get('relationship'),
                        priority_score=ref.get('priority_score'),
                        email=ref.get('email'),
                        affiliation=ref.get('affiliation'),
                        h_index=ref.get('h_index')
                    )

                st.success(f"Found {len(referees)} potential referees!")
                st.rerun()

            except Exception as e:
                st.error(f"Error: {e}")

    # Show existing referees
    st.divider()
    st.subheader("Your Referees")

    referees = db.get_user_referees(user_id)

    if referees:
        for ref in referees:
            with st.expander(f"👤 {ref['name']} (Score: {ref.get('priority_score', 0):.2f})"):
                col1, col2 = st.columns([2, 1])

                with col1:
                    st.write(f"**Relationship:** {ref.get('relationship', 'N/A')}")
                    st.write(f"**Affiliation:** {ref.get('affiliation', 'N/A')}")
                    st.write(f"**Status:** {ref.get('status', 'potential')}")

                    if ref.get('h_index'):
                        st.write(f"**H-index:** {ref['h_index']}")

                with col2:
                    new_status = st.selectbox(
                        "Status",
                        ['potential', 'contacted', 'agreed', 'declined', 'completed'],
                        key=f"status_{ref['id']}",
                        index=['potential', 'contacted', 'agreed', 'declined', 'completed'].index(ref.get('status', 'potential'))
                    )

                    if st.button("Update", key=f"update_{ref['id']}"):
                        db.update_referee(ref['id'], {'status': new_status})
                        st.success("Updated!")
                        st.rerun()

                # Generate email
                if st.button(f"Generate Request Email", key=f"email_{ref['id']}"):
                    email_agent = EmailPersonalizationAgent()

                    email_data = email_agent.generate_referee_request_email(
                        referee=ref,
                        applicant=st.session_state.user,
                        relationship=ref.get('relationship', 'colleague')
                    )

                    st.write("**Subject:**", email_data.get('subject'))
                    st.text_area("Email Body:", value=email_data.get('body'), height=300, key=f"email_body_{ref['id']}")
    else:
        st.info("No referees found. Click 'Find Referees' to start discovering potential recommenders.")


def show_export_page():
    """Export page for downloading petition package"""
    from utils.pdf_generator import PetitionPDFGenerator

    st.title("📦 Export Petition Package")

    user_id = st.session_state.user['id']
    db = get_db()

    # Get latest petition letter
    petition_content = db.get_latest_content(user_id, 'petition_letter')

    if not petition_content:
        st.warning("No petition letter generated yet. Please generate one first!")
        return

    st.subheader("Available Documents")

    col1, col2 = st.columns(2)

    with col1:
        st.write("✅ Petition Letter")
        if st.button("Download Petition Letter PDF"):
            try:
                generator = PetitionPDFGenerator()
                pdf_buffer = generator.generate_petition_letter_pdf(
                    letter_content=petition_content['content'],
                    applicant_name=st.session_state.user['full_name']
                )

                st.download_button(
                    label="⬇️ Download PDF",
                    data=pdf_buffer,
                    file_name="petition_letter.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"Error generating PDF: {e}")

    with col2:
        st.write("📄 Evidence List")
        evidence = db.get_user_evidence(user_id)
        st.write(f"Total evidence items: {len(evidence)}")

    st.divider()
    st.subheader("Next Steps")

    st.markdown("""
    ### Preparing Your Petition Package

    1. **Review** - Carefully review all generated documents
    2. **Collect Evidence** - Gather all supporting documents (diplomas, publications, etc.)
    3. **Reference Letters** - Follow up with referees
    4. **Legal Review** - Consider having an immigration attorney review
    5. **Submit** - File I-140 petition with USCIS

    💡 **Tip:** Keep copies of everything for your records
    """)


if __name__ == "__main__":
    main()
