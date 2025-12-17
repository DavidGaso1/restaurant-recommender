#!/bin/bash

# Restaurant Recommendation Frontend Startup Script

echo "🍽️  Starting Restaurant AI Frontend..."

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
  echo "📦 Installing dependencies..."
  npm install
fi

# Check if backend API is running
echo "🔍 Checking if backend API is running..."
if ! curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
  echo "⚠️  WARNING: Backend API is not running on http://localhost:8000"
  echo "   Please start the backend first with: python app.py"
  echo ""
fi

# Start dev server
echo "🚀 Starting development server on http://localhost:3000"
echo "📱 Open your browser and navigate to http://localhost:3000"
echo ""

npm run dev
