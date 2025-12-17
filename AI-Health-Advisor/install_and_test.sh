#!/bin/bash

# Nutridine AI Health Advisor - Installation and Testing Script
# This script will install all dependencies and verify the system works

echo " Nutridine AI Health Advisor - Installation & Testing"
echo "========================================================"
echo ""

# Navigate to project root
cd /Users/Shield/Donloads/restaurant-recommedation-system/AI-Health-Advisor

# Check Python version
echo "✓ Checking Python version..."
python3 --version
echo ""

# Activate virtual environment
echo "✓ Activating virtual environment..."
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "  Virtual environment activated!"
else
    echo "  Creating virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    echo "  Virtual environment created and activated!"
fi
echo ""

# Upgrade pip
echo "✓ Upgrading pip..."
python3 -m pip install --upgrade pip --quiet
echo "  Pip upgraded!"
echo ""

# Install core dependencies
echo "✓ Installing dependencies (this may take a few minutes)..."
echo "  Installing python-dotenv..."
python3 -m pip install python-dotenv --quiet

echo "  Installing pyyaml..."
python3 -m pip install pyyaml --quiet

echo "  Installing chromadb..."
python3 -m pip install chromadb==0.4.18 --quiet

echo "  Installing langchain..."
python3 -m pip install langchain==0.1.0 langchain-community==0.0.10 --quiet

echo "  Installing langchain integrations..."
python3 -m pip install langchain-google-genai langchain-groq langchain-huggingface langchain-text-splitters --quiet

echo "  Installing AI/ML libraries..."
python3 -m pip install torch transformers sentence-transformers --quiet

echo "  Installing web scraping tools..."
python3 -m pip install aiohttp beautifulsoup4 lxml --quiet

echo "  Installing utilities..."
python3 -m pip install certifi httpx --quiet

echo " All dependencies installed!"
echo ""

# Verify installations
echo "✓ Verifying installations..."
python3 -c "import dotenv; print('  ✓ python-dotenv')"
python3 -c "import yaml; print('  ✓ pyyaml')"
python3 -c "import chromadb; print('  ✓ chromadb')"
python3 -c "import langchain; print('  ✓ langchain')"
python3 -c "import torch; print('  ✓ torch')"
python3 -c "import transformers; print('  ✓ transformers')"
python3 -c "import sentence_transformers; print('  ✓ sentence-transformers')"
echo ""

# Check API keys
echo "✓ Checking API keys..."
python3 << 'PYEOF'
import os
from dotenv import load_dotenv

load_dotenv()

groq_key = os.getenv('GROQ_API_KEY')
google_key = os.getenv('GOOGLE_API_KEY')
usda_key = os.getenv('USDA_API_KEY')

if groq_key:
    print(f"  ✓ GROQ_API_KEY: {groq_key[:20]}...")
else:
    print("  ✗ GROQ_API_KEY: NOT SET")

if google_key:
    print(f"  ✓ GOOGLE_API_KEY: {google_key[:20]}...")
else:
    print("  ✗ GOOGLE_API_KEY: NOT SET")

if usda_key:
    print(f"  ✓ USDA_API_KEY: {usda_key[:20]}...")
else:
    print("  ✗ USDA_API_KEY: NOT SET")
PYEOF
echo ""

echo "========================================================"
echo " Installation Complete!"
echo "========================================================"
echo ""
echo " Next Steps:"
echo ""
echo "1. Initialize the vector database:"
echo "   cd Code && python3 vector_db_ingest.py"
echo ""
echo "2. Test the Health Advisor"
echo " python3 ai_health_advisor.py"
echo ""
echo "3. Test the RAG system:"
echo "   python3 vector_db_rag.py"
echo ""
echo "4. Run interactive chat:"
echo "   python3 interactive_chat.py"
echo ""
echo " You're all set! Happy coding!"
