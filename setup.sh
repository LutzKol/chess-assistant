#!/bin/bash

echo "🤖 Chess Assistant Setup Script"
echo "================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

echo "✓ pip3 found"
echo ""

# Install dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt --break-system-packages

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"
echo ""

# Check for Stockfish
echo "🔍 Checking for Stockfish..."

STOCKFISH_PATH=""

if command -v stockfish &> /dev/null; then
    STOCKFISH_PATH=$(which stockfish)
    echo "✓ Stockfish found at: $STOCKFISH_PATH"
else
    echo "⚠️  Stockfish not found in PATH"
    echo ""
    echo "Please install Stockfish:"
    echo "  Ubuntu/Debian: sudo apt-get install stockfish"
    echo "  macOS:         brew install stockfish"
    echo "  Windows:       Download from stockfishchess.org"
    echo ""
fi

# Set up .env file
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.template .env
    
    if [ -n "$STOCKFISH_PATH" ]; then
        # Update stockfish path in .env
        sed -i.bak "s|STOCKFISH_PATH=.*|STOCKFISH_PATH=$STOCKFISH_PATH|" .env
        rm .env.bak 2>/dev/null
    fi
    
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your ANTHROPIC_API_KEY"
    echo "   Get your key from: https://console.anthropic.com/"
else
    echo "ℹ️  .env file already exists (not overwriting)"
fi

echo ""
echo "================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your ANTHROPIC_API_KEY"
echo "  2. Run: python3 main.py"
echo ""
echo "Happy chess playing! ♟️"
