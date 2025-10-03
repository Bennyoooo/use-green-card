#!/usr/bin/env python3
"""
Setup verification script for NIW Application
Run this to check if everything is configured correctly
"""

import sys
from pathlib import Path

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 11:
        print("✅ Python version:", f"{version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print("❌ Python 3.11+ required. Current:", f"{version.major}.{version.minor}.{version.micro}")
        return False

def check_env_file():
    """Check if .env file exists and has required keys"""
    env_path = Path(".env")

    if not env_path.exists():
        print("❌ .env file not found")
        print("   Create it by copying .env.example: cp .env.example .env")
        return False

    with open(env_path) as f:
        content = f.read()

    required_keys = [
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY"
    ]

    missing_keys = []
    for key in required_keys:
        if key not in content or f"{key}=your_" in content or f"{key}=" in content and content.split(f"{key}=")[1].split('\n')[0].strip() == '':
            missing_keys.append(key)

    if missing_keys:
        print("❌ .env file missing or incomplete. Missing keys:")
        for key in missing_keys:
            print(f"   - {key}")
        return False
    else:
        print("✅ .env file configured")
        return True

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        "streamlit",
        "supabase",
        "langchain",
        "langchain_openai",
        "langchain_anthropic",
        "chromadb",
        "sentence_transformers",
        "scholarly",
        "PyPDF2",
        "python-docx",
        "reportlab"
    ]

    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print("❌ Missing packages:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        print("\n   Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All required packages installed")
        return True

def check_spacy_model():
    """Check if spaCy model is downloaded"""
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("✅ spaCy model 'en_core_web_sm' loaded")
        return True
    except Exception as e:
        print("❌ spaCy model not found")
        print("   Run: python -m spacy download en_core_web_sm")
        return False

def check_directories():
    """Check if required directories exist"""
    required_dirs = [
        "data",
        "data/uploads",
        "data/parsed",
        "data/generated",
        "chroma_db"
    ]

    missing_dirs = []
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            missing_dirs.append(dir_path)

    if missing_dirs:
        print("⚠️  Creating missing directories:")
        for dir_path in missing_dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            print(f"   - {dir_path}")

    print("✅ All required directories exist")
    return True

def test_database_connection():
    """Test Supabase connection"""
    try:
        from database import get_db
        db = get_db()
        print("✅ Supabase connection successful")
        return True
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        print("   Check your SUPABASE_URL and SUPABASE_KEY in .env")
        print("   Make sure you've run the schema.sql in your Supabase project")
        return False

def test_openai_api():
    """Test OpenAI API"""
    try:
        import config
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(model="gpt-4o-mini", api_key=config.OPENAI_API_KEY)
        response = llm.invoke("Say 'API working'")
        print("✅ OpenAI API connection successful")
        return True
    except Exception as e:
        print(f"❌ OpenAI API failed: {e}")
        print("   Check your OPENAI_API_KEY in .env")
        return False

def test_anthropic_api():
    """Test Anthropic API"""
    try:
        import config
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", api_key=config.ANTHROPIC_API_KEY)
        response = llm.invoke("Say 'API working'")
        print("✅ Anthropic API connection successful")
        return True
    except Exception as e:
        print(f"❌ Anthropic API failed: {e}")
        print("   Check your ANTHROPIC_API_KEY in .env")
        return False

def main():
    """Run all checks"""
    print("=" * 50)
    print("NIW Application Setup Verification")
    print("=" * 50)
    print()

    checks = [
        ("Python Version", check_python_version),
        ("Environment File", check_env_file),
        ("Dependencies", check_dependencies),
        ("spaCy Model", check_spacy_model),
        ("Directories", check_directories),
    ]

    results = []
    for name, check_func in checks:
        print(f"\nChecking {name}...")
        results.append(check_func())
        print()

    # Only test APIs if basic setup is complete
    if all(results):
        print("\n" + "=" * 50)
        print("Testing API Connections (this may take a moment)")
        print("=" * 50)
        print()

        api_checks = [
            ("Database", test_database_connection),
            ("OpenAI API", test_openai_api),
            ("Anthropic API", test_anthropic_api),
        ]

        for name, check_func in api_checks:
            print(f"\nTesting {name}...")
            results.append(check_func())
            print()

    # Summary
    print("\n" + "=" * 50)
    print("Summary")
    print("=" * 50)

    if all(results):
        print("\n✅ All checks passed! You're ready to run the app.")
        print("\nRun the application with:")
        print("  ./run.sh")
        print("\nor:")
        print("  source venv/bin/activate")
        print("  streamlit run app.py")
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        print("\nNeed help? Check QUICKSTART.md for troubleshooting.")

    print()

if __name__ == "__main__":
    main()
