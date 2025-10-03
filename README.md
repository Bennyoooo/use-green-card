# NIW Application Assistant

An AI-powered application to help prepare comprehensive National Interest Waiver (NIW) petitions.

## Features

- **Document Parsing**: Automatically extract key information from CVs and documents
- **Impact Narrative Generation**: Create compelling arguments for all 3 NIW prongs
- **Referee Discovery**: Find potential referees from coauthors, citers, and independent experts
- **Petition Letter Drafting**: Generate professional legal writing powered by AI
- **Evidence Management**: Organize and cite supporting documents
- **Export**: Generate PDFs ready for submission

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
Copy `.env.example` to `.env` and fill in your API keys:
- `SUPABASE_URL` and `SUPABASE_KEY`
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `SEMANTIC_SCHOLAR_API_KEY` (optional)

4. Run the application:
```bash
streamlit run app.py
```

## Project Structure

```
us_green_card/
├── agents/              # AI agents for different tasks
│   ├── parser.py       # Document parsing
│   ├── narrative.py    # NIW arguments generation
│   ├── legal_writer.py # Petition letter writing
│   ├── referee.py      # Referee discovery
│   └── email_gen.py    # Email personalization
├── database/           # Supabase database client
├── utils/              # Utility functions
│   ├── document_processing.py
│   ├── knowledge_base.py
│   ├── scholarly_api.py
│   └── pdf_generator.py
├── data/               # Local data storage
├── app.py              # Main Streamlit application
└── config.py           # Configuration management
```

## Technologies

- **Frontend**: Streamlit
- **Database**: Supabase (PostgreSQL + Vector DB)
- **LLMs**: OpenAI GPT-4, Anthropic Claude
- **Vector DB**: ChromaDB
- **Academic API**: Semantic Scholar, Google Scholar

## License

Private project - All rights reserved
