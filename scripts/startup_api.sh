#!/bin/bash
# startup_api.sh - Quick API startup script
# Run this to start the REST API server

cd "$(dirname "$0")"
source venv/bin/activate
pip install -r requirements.txt --quiet
echo "Starting REST API Server..."
echo ""
echo "🚀 API will be available at: http://localhost:8000"
echo "📖 Interactive Docs: http://localhost:8000/api/docs"
echo "📋 ReDoc: http://localhost:8000/api/redoc"
echo ""
echo "Press CTRL+C to stop the server"
echo ""
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
