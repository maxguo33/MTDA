#!/bin/bash

# Mandarin-to-English Medicine Order App - macOS Setup Script
# This script sets up the application on macOS

set -e

echo "================================="
echo "MTMDA macOS Setup Script"
echo "================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Step 1: Check/Install Homebrew Python
echo -e "${YELLOW}[1/6] Checking Python installation...${NC}"
if ! command -v brew &> /dev/null; then
    echo -e "${RED}Error: Homebrew is not installed.${NC}"
    echo "Please install Homebrew from https://brew.sh/"
    exit 1
fi

# Install Homebrew Python 3.9 (needed for working Tkinter on macOS)
if ! command -v /opt/homebrew/bin/python3.9 &> /dev/null; then
    echo "Installing Homebrew Python 3.9 with Tkinter support..."
    brew install python@3.9 python-tk@3.9
fi
PYTHON_VERSION=$(/opt/homebrew/bin/python3.9 --version)
echo -e "${GREEN}✓ Found $PYTHON_VERSION (Homebrew)${NC}"
export PYTHON_CMD="/opt/homebrew/bin/python3.9"
echo ""

# Step 2: Install Python dependencies
echo -e "${YELLOW}[2/6] Installing Python dependencies...${NC}"
if $PYTHON_CMD -m pip install -r requirements.txt; then
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${RED}Error: Failed to install Python dependencies${NC}"
    exit 1
fi
echo ""

# Step 3: Download Vosk model if needed
echo -e "${YELLOW}[3/6] Checking Vosk Mandarin model...${NC}"
VOSK_MODEL_DIR="$SCRIPT_DIR/models/vosk-model-small-cn-0.22"
if [ -d "$VOSK_MODEL_DIR" ]; then
    echo -e "${GREEN}✓ Vosk model already exists${NC}"
else
    echo "Downloading Vosk Mandarin model (~42MB)..."
    mkdir -p models
    cd models
    curl -L -o vosk-model-small-cn-0.22.zip https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
    unzip -q vosk-model-small-cn-0.22.zip
    rm vosk-model-small-cn-0.22.zip
    cd "$SCRIPT_DIR"
    echo -e "${GREEN}✓ Vosk model downloaded and extracted${NC}"
fi
echo ""

# Step 4: Create .env file
echo -e "${YELLOW}[4/6] Creating .env configuration file...${NC}"
cat > .env << EOF
VOSK_MODEL_PATH=$VOSK_MODEL_DIR
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:3b
EOF
echo -e "${GREEN}✓ .env file created${NC}"
echo ""

# Step 5: Check and install Ollama
echo -e "${YELLOW}[5/6] Checking Ollama installation...${NC}"
if command -v ollama &> /dev/null; then
    OLLAMA_VERSION=$(ollama --version)
    echo -e "${GREEN}✓ Ollama is installed: $OLLAMA_VERSION${NC}"
    
    # Check if Ollama is running
    if curl -s http://127.0.0.1:11434/api/tags &> /dev/null; then
        echo -e "${GREEN}✓ Ollama server is running${NC}"
        
        # Check if qwen2.5:3b model is available
        if ollama list | grep -q "qwen2.5:3b"; then
            echo -e "${GREEN}✓ Qwen 2.5 3B model is already installed${NC}"
        else
            echo -e "${YELLOW}Installing Qwen 2.5 3B model (this may take a few minutes)...${NC}"
            ollama pull qwen2.5:3b
            echo -e "${GREEN}✓ Qwen 2.5 3B model installed${NC}"
        fi
    else
        echo -e "${YELLOW}⚠ Ollama is installed but not running${NC}"
        echo "Starting Ollama server in the background..."
        ollama serve > /dev/null 2>&1 &
        sleep 3
        echo -e "${GREEN}✓ Ollama server started${NC}"
        
        # Pull the model
        echo -e "${YELLOW}Installing Qwen 2.5 3B model (this may take a few minutes)...${NC}"
        ollama pull qwen2.5:3b
        echo -e "${GREEN}✓ Qwen 2.5 3B model installed${NC}"
    fi
else
    echo -e "${RED}⚠ Ollama is not installed${NC}"
    echo ""
    echo "To install Ollama on macOS:"
    echo "  1. Visit: https://ollama.com"
    echo "  2. Download the macOS installer"
    echo "  3. Install Ollama"
    echo "  4. Run this script again"
    echo ""
    echo "Or install via Homebrew:"
    echo "  brew install ollama"
    echo ""
    echo -e "${YELLOW}Attempting to install Ollama via Homebrew...${NC}"
    
    if command -v brew &> /dev/null; then
        if brew install ollama; then
            echo -e "${GREEN}✓ Ollama installed via Homebrew${NC}"
            
            # Start Ollama
            echo "Starting Ollama server..."
            ollama serve > /dev/null 2>&1 &
            sleep 3
            
            # Pull the model
            echo -e "${YELLOW}Installing Qwen 2.5 3B model (this may take a few minutes)...${NC}"
            ollama pull qwen2.5:3b
            echo -e "${GREEN}✓ Qwen 2.5 3B model installed${NC}"
        else
            echo -e "${RED}Failed to install Ollama via Homebrew${NC}"
            echo "Please install it manually from https://ollama.com"
            exit 1
        fi
    else
        echo -e "${RED}Homebrew is not installed.${NC}"
        echo "Please install Ollama manually from https://ollama.com"
        exit 1
    fi
fi
echo ""

# Final summary
echo "================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "================================="
echo ""
echo "To run the application:"
echo "  /opt/homebrew/bin/python3.9 -m app.main"
echo ""
echo "Or run the start script:"
echo "  ./run_macos.sh"
echo ""
echo "Note: On first run, macOS may ask for microphone permissions."
echo "Make sure to grant access in System Settings > Privacy & Security > Microphone"
echo ""

