#!/bin/bash

# Quick start script for NIW Application

echo "🚀 Starting NIW Application Assistant..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Please create .env file with your API keys"
    echo "You can copy from .env.example"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Run Streamlit app
streamlit run app.py
