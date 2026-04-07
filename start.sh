#!/bin/bash

# Logistics AI System - Startup Script

echo "🚚 Logistics AI System - Starting..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env from template..."
    cp .env.template .env
    echo "✅ .env file created"
fi

# Check if Ollama is installed
echo "🤖 Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Warning: Ollama not found"
    echo ""
    echo "📥 Please install Ollama (FREE, no API key needed!):"
    echo "   Visit: https://ollama.ai/"
    echo ""
    echo "After installing, run:"
    echo "   ollama pull llama3.1"
    echo ""
    read -p "Press Enter after installing Ollama..."
fi

# Check if model is pulled
source .env
OLLAMA_MODEL=${OLLAMA_MODEL:-llama3.1}

echo "🔍 Checking if model '$OLLAMA_MODEL' is available..."
if ollama list | grep -q "$OLLAMA_MODEL"; then
    echo "✅ Model '$OLLAMA_MODEL' is ready"
else
    echo "📥 Pulling model '$OLLAMA_MODEL'..."
    ollama pull "$OLLAMA_MODEL"
fi

# Check Python version
echo "🐍 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found: Python $python_version"

# Check if requirements are installed
echo "📦 Checking dependencies..."
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "   Installing requirements..."
    pip install -r requirements.txt
else
    echo "   Dependencies already installed ✓"
fi

# Create uploads directory
mkdir -p uploads
echo "📁 Created uploads directory"

echo ""
echo "✅ All checks passed!"
echo ""
echo "🚀 Starting FastAPI server..."
echo ""
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""
echo "📱 To use the UI:"
echo "   Open frontend.html in your browser"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python3 main.py
