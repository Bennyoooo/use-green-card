#!/bin/bash

# NIW Application Setup Script

echo "🚀 Setting up NIW Application Assistant..."

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Download spaCy model
echo "Downloading spaCy English model..."
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your API keys!"
else
    echo ".env file already exists"
fi

# Create data directories
echo "Creating data directories..."
mkdir -p data/uploads
mkdir -p data/parsed
mkdir -p data/generated
mkdir -p chroma_db

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your API keys (Supabase, OpenAI, Anthropic)"
echo "2. Run the database schema in your Supabase project (see database/schema.sql)"
echo "3. Activate the virtual environment: source venv/bin/activate"
echo "4. Run the app: streamlit run app.py"
echo ""
echo "Happy building! 🎉"
