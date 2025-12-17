#!/bin/bash
# Local development script with domain configuration
# This allows you to test the domain setup locally before deploying

DOMAIN="onedgi.xyz"
LOCAL_IP="127.0.0.1"

echo "🚀 Starting local development environment"
echo "Domain: $DOMAIN"
echo ""

# Check if Docker is available
if command -v docker &> /dev/null; then
    echo "Using Docker Compose for local testing..."
    docker-compose up
else
    echo "Docker not found. Starting services manually..."
    
    # Start backend
    echo "Starting backend API..."
    source .venv/bin/activate
    python -m uvicorn api:app --host 0.0.0.0 --port 8000 &
    
    # Start frontend
    echo "Starting frontend..."
    cd frontend
    npm run dev &
    
    echo ""
    echo "✅ Services started!"
    echo "Frontend: http://localhost:3000"
    echo "Backend: http://localhost:8000"
    echo ""
    echo "For production deployment on $DOMAIN, run: ./deploy.sh"
fi
