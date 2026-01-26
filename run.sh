#!/bin/bash

# 1. Kill old processes (Clean Slate)
echo "💀 Killing old processes..."
pkill -f uvicorn
fuser -k 8000/tcp 2>/dev/null  # Force kill anything on 8000
fuser -k 8080/tcp 2>/dev/null  # Force kill anything on 8080

# 2. Start Redis
echo "📦 Starting Redis..."
docker-compose up -d

# 3. Start Server on PORT 8080 (Safer Port)
echo "🚀 Launching Ticket-Rush on Port 8080..."
uvicorn main:app --reload --host 0.0.0.0 --port 8080