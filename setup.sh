#!/bin/bash

# JARVIS Setup Script - Installs JARVIS as macOS background daemon

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
JARVIS_PATH="$SCRIPT_DIR"
HOME_DIR="$HOME"
USERNAME="$USER"

echo "================================"
echo "  JARVIS Installation Script"
echo "================================"
echo ""

# Check if Python 3.11+ is installed
echo "Checking Python installation..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python ${PYTHON_VERSION}"

# Create virtual environment if it doesn't exist
if [ ! -d "$JARVIS_PATH/venv" ]; then
    echo ""
    echo "Creating Python virtual environment..."
    python3 -m venv "$JARVIS_PATH/venv"
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source "$JARVIS_PATH/venv/bin/activate"

# Install dependencies
echo ""
echo "Installing Python dependencies... (this may take a few minutes)"
pip install -r "$JARVIS_PATH/requirements.txt" --quiet
echo "✓ Dependencies installed"

# Check for .env file
echo ""
echo "Setting up configuration..."
if [ ! -f "$JARVIS_PATH/.env" ]; then
    echo "⚠ .env file not found"
    echo "Creating .env from template..."
    cp "$JARVIS_PATH/.env.example" "$JARVIS_PATH/.env"
    echo ""
    echo "⚠ IMPORTANT: Please edit $JARVIS_PATH/.env and add your Gemini API key"
    echo "   Get your free API key from: https://ai.google.dev"
    echo ""
    read -p "Press Enter after you've added your API key..."
else
    echo "✓ .env file found"
fi

# Setup Launch Agent
echo ""
echo "Setting up macOS Launch Agent..."

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$HOME_DIR/Library/LaunchAgents"

# Create a temporary plist with substituted paths
PLIST_FILE="$HOME_DIR/Library/LaunchAgents/com.jarvis.agent.plist"
PLIST_TEMPLATE="$JARVIS_PATH/launch_agents/com.jarvis.agent.plist"

# Read the template and substitute paths
sed "s|JARVIS_PATH|$JARVIS_PATH|g; s|HOME_DIR|$HOME_DIR|g; s|USERNAME|$USERNAME|g" "$PLIST_TEMPLATE" > "$PLIST_FILE"

echo "✓ Launch Agent plist created at: $PLIST_FILE"

# Load the Launch Agent
echo ""
echo "Loading Launch Agent..."
launchctl load "$PLIST_FILE" 2>&1

if launchctl list | grep -q "com.jarvis.agent"; then
    echo "✓ Launch Agent loaded and will start on next login"
else
    echo "⚠ Warning: Could not verify Launch Agent loaded"
fi

# Create logs directory
mkdir -p "$HOME_DIR/Library/Logs"
touch "$HOME_DIR/Library/Logs/jarvis.log"
echo "✓ Logs directory created"

echo ""
echo "================================"
echo "  Installation Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Make sure you edited .env with your Gemini API key"
echo "2. Restart your Mac or run: launchctl start com.jarvis.agent"
echo "3. JARVIS will start automatically in the background"
echo ""
echo "To test JARVIS:"
echo "  - Clap your hands loudly"
echo "  - JARVIS should respond with a welcome message"
echo ""
echo "To view logs:"
echo "  tail -f ~/Library/Logs/jarvis.log"
echo ""
echo "To stop JARVIS:"
echo "  launchctl unload ~/Library/LaunchAgents/com.jarvis.agent.plist"
echo ""
echo "To start JARVIS again:"
echo "  launchctl load ~/Library/LaunchAgents/com.jarvis.agent.plist"
echo ""
