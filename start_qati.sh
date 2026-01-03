#!/bin/bash
# QATI Startup Script - Interactive Mode
# Manages Ollama and QATI server lifecycle with live logs

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="/home/milo/Documentos/DEV/QATI"
VENV_DIR="$PROJECT_DIR/venv"
OLLAMA_MODELS_PATH="/srv/ollama/models"

# Cleanup function
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down QATI...${NC}"
    exit 0
}

trap cleanup SIGINT SIGTERM

clear
echo -e "${CYAN}╔════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║       QATI Platform Manager           ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════╝${NC}"
echo ""

# Function to check if Ollama is running
check_ollama() {
    if systemctl is-active --quiet ollama; then
        echo -e "${GREEN}✓${NC} Ollama service is running"
        return 0
    else
        echo -e "${YELLOW}⚠${NC} Ollama service is not running"
        return 1
    fi
}

# Function to start Ollama
start_ollama() {
    echo -e "${BLUE}→${NC} Starting Ollama service..."
    sudo systemctl start ollama
    sleep 2
    
    if check_ollama; then
        echo -e "${GREEN}✓${NC} Ollama started successfully"
        
        # Wait for Ollama API to be fully ready
        echo -e "${BLUE}→${NC} Waiting for Ollama API to be ready..."
        sleep 3
        
        # Check if Ollama API is responsive
        if ! curl -s http://127.0.0.1:11434/api/tags > /dev/null 2>&1; then
            echo -e "${RED}✗${NC} Ollama API is not responding!"
            echo -e "${YELLOW}  Please check Ollama service status${NC}"
            exit 1
        fi
        echo -e "${GREEN}✓${NC} Ollama API is responsive"
        
        # Verify models are accessible
        echo -e "${BLUE}→${NC} Verifying required models..."
        MODELS_OK=true
        
        if ollama list | grep -q "gemma2:9b"; then
            echo -e "${GREEN}✓${NC} gemma2:9b model found"
        else
            echo -e "${RED}✗${NC} gemma2:9b model not found!"
            echo -e "${YELLOW}  Run: ollama pull gemma2:9b${NC}"
            MODELS_OK=false
        fi
        
        if ollama list | grep -q "nomic-embed-text"; then
            echo -e "${GREEN}✓${NC} nomic-embed-text model found"
        else
            echo -e "${RED}✗${NC} nomic-embed-text model not found!"
            echo -e "${YELLOW}  Run: ollama pull nomic-embed-text${NC}"
            MODELS_OK=false
        fi
        
        if [ "$MODELS_OK" = false ]; then
            echo -e "${RED}✗${NC} Required models are missing. Cannot start QATI."
            exit 1
        fi
        
        echo -e "${GREEN}✓${NC} All required models are available"
        
        # Preload gemma2:9b model into memory
        echo -e "${BLUE}→${NC} Preloading gemma2:9b into memory..."
        if echo "" | timeout 10 ollama run gemma2:9b > /dev/null 2>&1; then
            echo -e "${GREEN}✓${NC} Model loaded and ready"
        else
            echo -e "${YELLOW}⚠${NC} Could not preload model (will load on first use)"
        fi
    else
        echo -e "${RED}✗${NC} Failed to start Ollama"
        exit 1
    fi
}

# Function to restart Ollama
restart_ollama() {
    echo -e "${BLUE}→${NC} Restarting Ollama service..."
    sudo systemctl restart ollama
    sleep 2
    
    if check_ollama; then
        echo -e "${GREEN}✓${NC} Ollama restarted successfully"
    else
        echo -e "${RED}✗${NC} Failed to restart Ollama"
        exit 1
    fi
}

# Main logic
echo -e "${BLUE}[1/3] Checking Database...${NC}"

# Check if database is running
if sudo docker ps | grep -q qati_db; then
    echo -e "${GREEN}✓${NC} Database is running"
else
    echo -e "${YELLOW}⚠${NC} Database is not running"
    read -p "$(echo -e ${YELLOW}Start database? [Y/n]:${NC} )" -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Nn]$ ]]; then
        echo -e "${BLUE}→${NC} Starting database..."
        cd "$PROJECT_DIR"
        sudo docker-compose up -d qati_db
        echo -e "${BLUE}→${NC} Waiting for database to be ready..."
        sleep 5
        
        # Wait for database to be healthy
        for i in {1..30}; do
            if sudo docker exec qati_db pg_isready -U qati_user -d qati_db > /dev/null 2>&1; then
                echo -e "${GREEN}✓${NC} Database is ready"
                break
            fi
            if [ $i -eq 30 ]; then
                echo -e "${RED}✗${NC} Database failed to start"
                exit 1
            fi
            sleep 1
        done
    else
        echo -e "${RED}✗${NC} Cannot start QATI without database"
        exit 1
    fi
fi

echo ""
echo -e "${BLUE}[2/3] Checking Ollama...${NC}"
if check_ollama; then
    read -p "$(echo -e ${YELLOW}Ollama is running. Restart it? [y/N]:${NC} )" -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        restart_ollama
    fi
else
    start_ollama
fi

echo ""
echo -e "${BLUE}[3/3] Starting QATI Server...${NC}"

cd "$PROJECT_DIR"

# Activate virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}✗${NC} Virtual environment not found at $VENV_DIR"
    echo -e "${YELLOW}  Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt${NC}"
    exit 1
fi

source "$VENV_DIR/bin/activate"

echo -e "${GREEN}✓${NC} Virtual environment activated"
echo ""
echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     QATI Platform Starting! 🚀         ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}Web Interface:${NC} ${YELLOW}http://localhost:7777${NC}"
echo -e "${CYAN}API Docs:${NC}      ${YELLOW}http://localhost:7777/docs${NC}"
echo ""
echo -e "${MAGENTA}Press Ctrl+C to stop the server${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo ""

# Wait a moment before showing prompt
sleep 1

# Show prompt to open browser
echo -e "${CYAN}Press any key to open the web interface in your browser...${NC}"
read -n 1 -s -r -t 5 key || true
if [ ! -z "$key" ]; then
    xdg-open http://localhost:7777 2>/dev/null || echo -e "${YELLOW}Could not auto-open browser. Please visit http://localhost:7777${NC}"
fi

echo ""
echo -e "${GREEN}Starting QATI server (logs below):${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo ""

# Run QATI in foreground with colored output
PYTHONPATH=. python3 src/agno_app/qati_agno_agent.py

