#!/bin/bash

# NUTRIDINE FIX-ALL SCRIPT
# This will fix everything and test your system

echo " Nutridine AI Health Advisor - Complete Fix & Test"
echo "====================================================="
echo ""

# Go to project directory
cd /Users/Shield/Donloads/restaurant-recommedation-system/AI-Health-Advisor

# Activate virtual environment
echo "1  Activating virtual environment..."
source .venv/bin/activate
echo "   ✓ Virtual environment activated"
echo ""

# Install/upgrade pip
echo "2  Upgrading pip..."
python3 -m pip install --upgrade pip --quiet
echo "   ✓ Pip upgraded"
echo ""

# Install all dependencies
echo "3  Installing all dependencies..."
python3 -m pip install python-dotenv pyyaml chromadb==0.4.18 langchain==0.1.0 langchain-community==0.0.10 langchain-google-genai langchain-groq langchain-huggingface langchain-text-splitters torch transformers sentence-transformers aiohttp beautifulsoup4 lxml certifi httpx --quiet
echo "   ✓ All dependencies installed"
echo ""

# Run system test
echo "4  Running system tests..."
echo ""
cd Code
python3 test_system.py

echo ""
echo "====================================================="
echo " Setup Complete!"
echo "====================================================="
echo ""
echo "To use the system:"
echo "  1. cd /Users/Shield/Donloads/restaurant-recommedation-system/AI-Health-Advisor/Code"
echo "  2. python3 ai_health_advisor.py"
echo ""
