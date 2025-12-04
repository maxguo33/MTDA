#!/bin/bash

# Mandarin-to-English Medicine Order App - macOS Run Script
# This script checks prerequisites and runs the application

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "================================="
echo "MTMDA - Starting Application"
echo "================================="
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${RED}Error: .env file not found${NC}"
    echo "Please run ./setup_macos.sh first"
    exit 1
fi

# Check if Vosk model exists
source .env
if [ ! -d "$VOSK_MODEL_PATH" ]; then
    echo -e "${RED}Error: Vosk model not found at: $VOSK_MODEL_PATH${NC}"
    echo "Please run ./setup_macos.sh first"
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://127.0.0.1:11434/api/tags &> /dev/null; then
    echo -e "${YELLOW}⚠ Ollama server is not running${NC}"
    echo "Starting Ollama server in the background..."
    
    if command -v ollama &> /dev/null; then
        ollama serve > /dev/null 2>&1 &
        sleep 3
        echo -e "${GREEN}✓ Ollama server started${NC}"
    else
        echo -e "${RED}Error: Ollama is not installed${NC}"
        echo "Please run ./setup_macos.sh first"
        exit 1
    fi
else
    echo -e "${GREEN}✓ Ollama server is running${NC}"
fi

# Check if Qwen model is available
if ! ollama list | grep -q "qwen2.5:3b"; then
    echo -e "${YELLOW}⚠ Qwen 2.5 3B model not found${NC}"
    echo "Pulling model (this may take a few minutes)..."
    ollama pull qwen2.5:3b
    echo -e "${GREEN}✓ Model ready${NC}"
else
    echo -e "${GREEN}✓ Qwen 2.5 3B model is available${NC}"
fi

echo ""
echo -e "${GREEN}Starting application...${NC}"
echo ""
echo "Note: On first run, macOS may ask for microphone permissions."
echo "Make sure to grant access in System Settings > Privacy & Security > Microphone"
echo ""

# Run the application with Homebrew Python (has working Tkinter)
if [ -f "/opt/homebrew/bin/python3.9" ]; then
    /opt/homebrew/bin/python3.9 -m app.main
else
    echo -e "${RED}Error: Homebrew Python 3.9 not found${NC}"
    echo "Please run ./setup_macos.sh first"
    exit 1
fi

