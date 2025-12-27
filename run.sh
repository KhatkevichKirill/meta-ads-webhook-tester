#!/bin/bash
# Script to run the server with automatic environment activation

cd "$(dirname "$0")"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Running setup.sh..."
    ./setup.sh
fi

# Activate virtual environment
source venv/bin/activate

# Start the server
echo "🚀 Starting Facebook Webhook Sender..."
python webhook_sender.py
