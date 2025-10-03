"""
Configuration management for NIW Application System
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
PARSED_DIR = DATA_DIR / "parsed"
GENERATED_DIR = DATA_DIR / "generated"
CHROMA_DIR = BASE_DIR / "chroma_db"

# Create directories if they don't exist
for directory in [DATA_DIR, UPLOADS_DIR, PARSED_DIR, GENERATED_DIR, CHROMA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# LLM API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Academic APIs
SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "")

# Application Settings
APP_ENV = os.getenv("APP_ENV", "development")
DEBUG = APP_ENV == "development"

# LLM Model Configurations
GPT4_MODEL = "gpt-4o"
CLAUDE_MODEL = "claude-3-5-sonnet-20241022"

# Temperature settings for different agents
PARSER_TEMPERATURE = 0.0  # Deterministic parsing
NARRATIVE_TEMPERATURE = 0.3  # Slightly creative
LEGAL_TEMPERATURE = 0.2  # Conservative, formal
EMAIL_TEMPERATURE = 0.4  # More personable

# Vector DB Settings
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# NIW Specific Settings
NIW_LETTER_MAX_PAGES = 15
REFEREE_COUNT_TARGET = 5
