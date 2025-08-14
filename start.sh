#!/bin/bash

# Druid Fortune Project Startup Script

echo "🌳 Starting Druid Fortune Project..."

# Create logs directory if it doesn't exist
mkdir -p logs

# Set environment variables
export GOOGLE_API_KEY="${GOOGLE_API_KEY:-$(cat .env | grep GOOGLE_API_KEY | cut -d '=' -f2)}"

# Check if API key is set
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ Error: GOOGLE_API_KEY not set in environment or .env file"
    exit 1
fi

echo "✅ Environment variables loaded"

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo "🌳 Starting Druid Fortune API server..."
python server.py
