#!/bin/bash
# Quick setup script

set -e

echo "🚀 Setting up Facebook Webhook Sender..."
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Update pip
echo "⬆️  Updating pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 To use:"
echo "   1. source venv/bin/activate  (activate environment)"
echo "   2. python webhook_sender.py  (start server)"
echo ""
echo "   Or use run.sh for automatic startup"
echo ""
