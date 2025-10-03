# NIW Application Assistant - Project Summary

## 📋 Project Overview

A comprehensive AI-powered system to assist with preparing National Interest Waiver (NIW) immigration petitions. Built with Python, Streamlit, and multiple AI agents powered by GPT-4o and Claude 3.5 Sonnet.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────┐
│         Frontend (Streamlit)                │
│  - Document Upload                          │
│  - Dashboard                                │
│  - Petition Generator                       │
│  - Referee Manager                          │
│  - PDF Exporter                             │
└────────────────┬────────────────────────────┘
                 │
                 │ Python Application
                 │
┌────────────────▼────────────────────────────┐
│         AI Agent Layer                      │
│                                             │
│  ┌──────────────┐  ┌──────────────┐       │
│  │Document      │  │Impact        │       │
│  │Parser Agent  │  │Narrative     │       │
│  │(GPT-4o)      │  │Agent         │       │
│  └──────────────┘  │(Claude 3.5)  │       │
│                    └──────────────┘       │
│  ┌──────────────┐  ┌──────────────┐       │
│  │Legal Writer  │  │Referee       │       │
│  │Agent         │  │Discovery     │       │
│  │(Claude 3.5)  │  │(GPT-4o)      │       │
│  └──────────────┘  └──────────────┘       │
│                                             │
│  ┌──────────────┐                          │
│  │Email         │                          │
│  │Generator     │                          │
│  │(GPT-4o)      │                          │
│  └──────────────┘                          │
└────────────────┬────────────────────────────┘
                 │
        ┌────────┼────────┐
        │        │        │
        ▼        ▼        ▼
┌─────────┐ ┌─────────┐ ┌─────────────┐
│Supabase │ │ChromaDB │ │External APIs│
│Postgres │ │         │ │             │
│         │ │Vector   │ │- Scholarly  │
│- Users  │ │Store    │ │- Semantic   │
│- Docs   │ │         │ │  Scholar    │
│- Evidence│ │RAG     │ │- OpenAI     │
│- Referees│ │Search  │ │- Anthropic  │
│- Vector │ │         │ │             │
│ (pgvec) │ │         │ │             │
└─────────┘ └─────────┘ └─────────────┘
```

## 📁 Complete File Structure

```
us_green_card/
│
├── Core Application
│   ├── app.py                          # Main Streamlit application (900+ lines)
│   ├── config.py                       # Configuration management
│   └── requirements.txt                # Python dependencies
│
├── AI Agents (agents/)
│   ├── __init__.py                     # Agent exports
│   ├── parser.py                       # Document parsing with GPT-4o
│   ├── narrative.py                    # Impact narrative generation (Claude)
│   ├── legal_writer.py                 # Legal document writing (Claude)
│   ├── referee.py                      # Referee discovery and ranking
│   └── email_gen.py                    # Email personalization
│
├── Database Layer (database/)
│   ├── schema.sql                      # PostgreSQL schema with pgvector
│   ├── supabase_client.py             # Database client wrapper
│   └── __init__.py
│
├── Utilities (utils/)
│   ├── document_processing.py          # PDF/DOCX parsing
│   ├── scholarly_api.py               # Academic API integration
│   ├── knowledge_base.py              # ChromaDB vector store
│   ├── pdf_generator.py               # PDF export functionality
│   └── __init__.py
│
├── Scripts
│   ├── setup.sh                        # Automated setup script
│   ├── run.sh                          # Quick start script
│   └── verify_setup.py                 # Setup verification tool
│
├── Documentation
│   ├── README.md                       # Main documentation
│   ├── QUICKSTART.md                   # Quick start guide
│   └── PROJECT_SUMMARY.md             # This file
│
├── Configuration
│   ├── .env.example                    # Environment template
│   └── .gitignore                      # Git ignore rules
│
└── Data Directories (created on setup)
    ├── data/uploads/                   # Uploaded documents
    ├── data/parsed/                    # Parsed data
    ├── data/generated/                 # Generated content
    └── chroma_db/                      # Vector database storage
```

## 🤖 AI Agent Details

### 1. Document Parser Agent (`agents/parser.py`)
- **Model**: OpenAI GPT-4o
- **Purpose**: Extract structured data from CVs, publications
- **Key Functions**:
  - `parse_cv_with_llm()` - Enhanced CV parsing
  - `extract_achievements_for_niw()` - Map achievements to NIW prongs
  - `parse_publication_metadata()` - Extract paper metadata
  - `categorize_document()` - Auto-detect document type

### 2. Impact Narrative Agent (`agents/narrative.py`)
- **Model**: Anthropic Claude 3.5 Sonnet
- **Purpose**: Generate persuasive narratives for NIW arguments
- **Key Functions**:
  - `generate_niw_arguments()` - Create 3-prong arguments
  - `generate_field_importance_statement()` - Field significance
  - `generate_achievement_narrative()` - Transform data to narrative
  - `synthesize_expertise_statement()` - Comprehensive expertise summary

### 3. Legal Writing Agent (`agents/legal_writer.py`)
- **Model**: Anthropic Claude 3.5 Sonnet (16K tokens)
- **Purpose**: Draft formal legal documents
- **Key Functions**:
  - `generate_petition_letter()` - Complete I-140 petition (8-12 pages)
  - `generate_reference_letter_template()` - Reference letter scaffolds
  - `generate_exhibit_list()` - Formatted exhibit catalog
  - `check_letter_quality()` - Quality assessment

### 4. Referee Discovery Agent (`agents/referee.py`)
- **Model**: OpenAI GPT-4o + Academic APIs
- **Purpose**: Find and rank potential referees
- **Key Functions**:
  - `discover_referees()` - Multi-source referee discovery
  - `enrich_referee_data()` - Add h-index, citations from Scholar
  - `categorize_referees()` - Group by relationship type
  - `recommend_referee_mix()` - Optimal 5-referee selection

### 5. Email Personalization Agent (`agents/email_gen.py`)
- **Model**: OpenAI GPT-4o
- **Purpose**: Generate personalized outreach emails
- **Key Functions**:
  - `generate_referee_request_email()` - Initial request
  - `generate_follow_up_email()` - Polite follow-ups
  - `generate_thank_you_email()` - After receiving letter
  - `generate_letter_guidelines_email()` - Writing instructions

## 🗄️ Database Schema

### Core Tables
1. **users** - User accounts
2. **user_profiles** - Extended profile data, NIW arguments
3. **documents** - Uploaded files with parsed JSONB data
4. **evidence_items** - Extracted achievements mapped to NIW prongs
5. **referees** - Potential recommenders with scores
6. **referee_requests** - Outreach tracking
7. **generated_content** - Versioned petition letters
8. **document_embeddings** - Vector embeddings (384-dim) for RAG

### Key Features
- **pgvector extension** for semantic search
- **JSONB columns** for flexible structured data
- **Automatic timestamps** with triggers
- **IVFFlat index** for fast vector similarity

## 🔧 Utility Modules

### Document Processing (`utils/document_processing.py`)
- **CVParser**: Extracts education, experience, publications, awards
- **PublicationParser**: Parses academic papers
- **DocumentParser**: Base class for PDF/DOCX extraction
- Supports: PDF (PyPDF2, pdfplumber), DOCX, TXT

### Scholarly API (`utils/scholarly_api.py`)
- **Google Scholar** integration (via scholarly library)
- **Semantic Scholar** API client
- Functions:
  - Author search and metrics
  - Publication retrieval
  - Coauthor discovery
  - Citation analysis
  - Referee recommendations

### Knowledge Base (`utils/knowledge_base.py`)
- **ChromaDB** wrapper for local vector storage
- **Sentence-Transformers** embeddings (all-MiniLM-L6-v2)
- Features:
  - Semantic search over documents
  - Evidence matching for claims
  - Chunking with overlap (1000 chars, 200 overlap)
  - Metadata filtering

### PDF Generator (`utils/pdf_generator.py`)
- **ReportLab**-based PDF creation
- Custom styles for legal documents
- Functions:
  - Petition letter PDF (formatted, multi-page)
  - Exhibit list PDF
  - Cover letter PDF

## 🎨 Streamlit Frontend (`app.py`)

### Pages
1. **Landing Page** - Introduction for new users
2. **Dashboard** - Progress overview, quick actions
3. **Upload Documents** - File upload with auto-parsing
4. **Profile & CV** - User information, evidence summary
5. **Generate Petition** - NIW arguments + letter generation
6. **Find Referees** - Discovery, management, email generation
7. **Export** - PDF download, submission checklist

### Key Features
- Session state management
- Real-time parsing feedback
- Inline editing of generated content
- Progress tracking (% completion)
- Multi-step workflows with spinners

## 📊 Data Flow

### Document Upload Flow
```
User uploads PDF
    ↓
Save to data/uploads/
    ↓
Create DB record (documents table)
    ↓
Parse with regex/libraries
    ↓
Enhance with LLM (DocumentParserAgent)
    ↓
Save parsed data to DB (JSONB)
    ↓
Chunk and embed text
    ↓
Store in ChromaDB (vector search)
    ↓
Extract evidence items → evidence_items table
```

### Petition Generation Flow
```
User profile + evidence + impact data
    ↓
ImpactNarrativeAgent.generate_niw_arguments()
    ↓
Save to user_profiles.niw_arguments (JSONB)
    ↓
EvidenceMatcher.match_evidence_to_arguments()
    ↓
Semantic search in ChromaDB
    ↓
LegalWritingAgent.generate_petition_letter()
    ↓
Save to generated_content table
    ↓
User edits in Streamlit text_area
    ↓
Export to PDF (ReportLab)
```

### Referee Discovery Flow
```
User provides name + publications
    ↓
RefereeDiscoveryAgent.discover_referees()
    ↓
scholarly: Get coauthors
    ↓
Semantic Scholar API: Get citers
    ↓
CV parsing: Extract mentioned collaborators
    ↓
Score referees (relationship, h-index, shared work)
    ↓
Save top 20 to referees table
    ↓
Enrich with Google Scholar data
    ↓
User selects referees
    ↓
EmailPersonalizationAgent.generate_request_email()
    ↓
Save to referee_requests table
```

## 🔑 API Usage Breakdown

### OpenAI GPT-4o
- **Document parsing**: ~500 tokens/document = $0.0075
- **Referee discovery**: ~300 tokens = $0.0045
- **Email generation**: ~200 tokens/email = $0.003
- **Total per application**: ~$0.05-0.10

### Anthropic Claude 3.5 Sonnet
- **NIW arguments**: ~3000 tokens = $0.09
- **Petition letter**: ~12000 tokens = $0.36
- **Total per application**: ~$0.45-0.60

### Academic APIs
- **Google Scholar** (scholarly): Free, rate-limited
- **Semantic Scholar**: Free tier (5000/5min)

### Supabase
- **Free tier**: 500MB DB, 1GB storage, 2GB bandwidth
- **Sufficient** for single-user prototype

## 🚀 Setup & Running

### One-Time Setup
```bash
./setup.sh           # Install dependencies, create dirs
nano .env            # Add API keys
./verify_setup.py    # Check configuration
```

### Run Application
```bash
./run.sh            # Quick start
# or
source venv/bin/activate
streamlit run app.py
```

### Database Setup
1. Copy `database/schema.sql`
2. Paste in Supabase SQL Editor
3. Run query

## 📦 Deliverables

### For Users
1. **Petition Letter** (8-12 pages PDF)
2. **Exhibit List** (PDF)
3. **Cover Letter** (PDF)
4. **Referee Contact Emails** (text)
5. **Evidence Summary** (database)

### Data Persistence
- **Uploaded documents**: `data/uploads/`
- **Generated PDFs**: `data/generated/`
- **Structured data**: Supabase PostgreSQL
- **Vector embeddings**: ChromaDB + Supabase pgvector

## 🎯 Core Features Implemented

✅ **Document Processing**
- Multi-format parsing (PDF, DOCX, TXT)
- Regex + LLM extraction
- Section identification
- Named entity recognition

✅ **Evidence Management**
- Automatic extraction from documents
- Categorization (education, publications, awards)
- Mapping to NIW prongs (1, 2, 3)
- Semantic search

✅ **NIW Argument Generation**
- 3-prong framework
- Field importance statements
- Achievement narratives
- Future contributions

✅ **Legal Document Writing**
- I-140 petition letters (formal, persuasive)
- Reference letter templates
- Exhibit lists
- Cover letters

✅ **Referee Discovery**
- Multi-source search (Scholar, Semantic Scholar, CV)
- Scoring algorithm (relationship, h-index, citations)
- Categorization (independent, collaborator, mentor)
- Optimal mix recommendations

✅ **Email Automation**
- Personalized requests
- Follow-ups
- Thank you notes
- Letter-writing guidelines

✅ **PDF Export**
- Professional formatting
- Legal document styles
- Multi-page support

## 🔒 Security Considerations

- **.env file**: Gitignored, never committed
- **API keys**: Server-side only, not exposed to browser
- **File uploads**: Saved locally, not publicly accessible
- **Database**: Row-level security possible with Supabase
- **Single-user**: No authentication complexity needed

## 📈 Performance Characteristics

### Response Times
- **Document upload**: 5-15 seconds (parsing + embedding)
- **NIW arguments**: 15-30 seconds (LLM generation)
- **Petition letter**: 45-90 seconds (long-form writing)
- **Referee discovery**: 30-60 seconds (API calls)
- **PDF export**: 2-5 seconds

### Scalability Limits (Current Design)
- **Users**: 1 (prototype)
- **Documents**: ~100 per user
- **Vector DB**: ~10,000 chunks (adequate for personal use)
- **Concurrent requests**: 1 (Streamlit single-thread)

## 🛠️ Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Streamlit | Web UI |
| Backend | Python 3.11+ | Application logic |
| Database | Supabase (PostgreSQL) | Structured data |
| Vector Store | ChromaDB | Semantic search |
| Vector Extension | pgvector | Supabase embeddings |
| LLM (Parsing) | OpenAI GPT-4o | Fast, cost-effective |
| LLM (Writing) | Claude 3.5 Sonnet | Long-form, legal |
| Embeddings | Sentence-Transformers | Local, fast |
| PDF Parsing | PyPDF2, pdfplumber | Text extraction |
| DOCX Parsing | python-docx | Word documents |
| NER | spaCy | Entity extraction |
| PDF Generation | ReportLab | Professional PDFs |
| Academic APIs | scholarly, Semantic Scholar | Publication data |

## 🎓 Use Cases Covered

1. **PhD graduates** seeking EB-2 NIW
2. **Postdocs** with publication records
3. **Researchers** with citations and impact
4. **Industry scientists** with patents/innovations
5. **Academics** with teaching + research

## ⚠️ Limitations & Disclaimers

### Technical Limitations
- Single-user only
- English language only
- Requires stable internet (API calls)
- Not optimized for mobile

### Legal Limitations
- **NOT legal advice**
- **NOT a replacement for attorneys**
- Generated content requires review
- No guarantee of petition approval

### Recommended Use
- Use as drafting assistant
- Have attorney review all documents
- Verify all factual claims
- Supplement with professional guidance

## 🔮 Future Enhancement Ideas

- [ ] Multi-user support with authentication
- [ ] EB-1A petition support
- [ ] Citation tracking integration (Google Scholar alerts)
- [ ] Automatic exhibit organization
- [ ] Form I-140 field population
- [ ] Multi-language support (Spanish, Chinese)
- [ ] Reference letter quality scoring
- [ ] Integration with legal practice management systems
- [ ] Mobile-responsive design
- [ ] Batch document processing
- [ ] Email sending integration (Gmail API)
- [ ] Progress notifications (email, SMS)

## 📞 Support & Resources

### Documentation
- [README.md](README.md) - Full documentation
- [QUICKSTART.md](QUICKSTART.md) - Get started fast
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - This file

### Verification
- Run `./verify_setup.py` to check configuration

### Troubleshooting
- Check console for error messages
- Verify API keys in `.env`
- Ensure database schema is applied
- Check internet connectivity for API calls

---

**Built with ❤️ for NIW applicants**

*Last updated: 2025-09-30*
