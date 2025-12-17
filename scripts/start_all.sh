#!/bin/bash
# Start all services

# Kill any existing processes on ports 8000 and 5173/3000
echo "🧹 Cleaning up ports..."
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:5173 | xargs kill -9 2>/dev/null
lsof -ti:3000 | xargs kill -9 2>/dev/null

# Start Backend
echo "🚀 Starting Backend..."
source .venv/bin/activate
python start_api.py > backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend started with PID $BACKEND_PID"

# Start Frontend
echo "🚀 Starting Frontend..."
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..
echo "Frontend started with PID $FRONTEND_PID"

# Start Tunnel
echo "🚀 Starting Cloudflare Tunnel..."
cloudflared tunnel --protocol http2 run restaurant-recommendation > tunnel.log 2>&1 &
TUNNEL_PID=$!
echo "Tunnel started with PID $TUNNEL_PID"

echo "✅ All services started!"
echo "Backend logs: tail -f backend.log"
echo "Frontend logs: tail -f frontend.log"
echo "Tunnel logs: tail -f tunnel.log"

# Wait for user input to stop
read -p "Press Enter to stop all services..."

kill $BACKEND_PID
kill $FRONTEND_PID
kill $TUNNEL_PID
echo "🛑 Services stopped"
