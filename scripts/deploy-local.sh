#!/usr/bin/env bash
set -euo pipefail

# ─── ResumeForge Local Deployment Script ──────────────────────
# This script deploys the entire ResumeForge stack locally
# using Docker Compose. Run from the project root directory.
#
# Usage: ./scripts/deploy-local.sh
# ──────────────────────────────────────────────────────────────

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

log() { echo -e "${GREEN}[ResumeForge]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║       ResumeForge Local Deployer         ║${NC}"
echo -e "${CYAN}║     AI-Powered Resume Builder v1.0       ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════╝${NC}"
echo ""

# ─── Step 1: Check Prerequisites ──────────────────────────────
log "Checking prerequisites..."

command -v docker >/dev/null 2>&1 || error "Docker is not installed. Install from https://docker.com"
command -v docker compose >/dev/null 2>&1 || command -v docker-compose >/dev/null 2>&1 || error "Docker Compose not found"

DOCKER_COMPOSE="docker compose"
if ! docker compose version >/dev/null 2>&1; then
    DOCKER_COMPOSE="docker-compose"
fi

log "✓ Docker found: $(docker --version | head -1)"
log "✓ Docker Compose found"

# ─── Step 2: Environment Setup ────────────────────────────────
log "Setting up environment..."

if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        warn ".env created from .env.example - Please edit with your API keys!"
        echo ""
        echo -e "${YELLOW}  IMPORTANT: Edit .env and add your API keys:${NC}"
        echo "  - CLAUDE_API_KEY (from https://console.anthropic.com)"
        echo "  - GEMINI_API_KEY (from https://aistudio.google.com)"
        echo ""
        read -p "  Press Enter to continue (or Ctrl+C to edit .env first)..."
    else
        error ".env.example not found!"
    fi
fi

source .env 2>/dev/null || true

# Validate critical env vars
if [ -z "${CLAUDE_API_KEY:-}" ] && [ -z "${GEMINI_API_KEY:-}" ]; then
    warn "No AI API keys configured. AI features will not work."
    warn "Add CLAUDE_API_KEY or GEMINI_API_KEY to .env"
fi

log "✓ Environment configured"

# ─── Step 3: Generate Security Keys ───────────────────────────
if grep -q "change-this" .env 2>/dev/null; then
    log "Generating secure SECRET_KEY..."
    NEW_SECRET=$(openssl rand -base64 48 2>/dev/null || python3 -c "import secrets; print(secrets.token_urlsafe(64))" 2>/dev/null || head -c 64 /dev/urandom | base64 | tr -d '\n')
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "s|change-this-to-a-random-64-char-string-in-production|$NEW_SECRET|g" .env
    else
        sed -i "s|change-this-to-a-random-64-char-string-in-production|$NEW_SECRET|g" .env
    fi
    log "✓ Secret key generated"
fi

# ─── Step 4: Stop Existing Containers ─────────────────────────
log "Stopping existing containers..."
$DOCKER_COMPOSE down --remove-orphans 2>/dev/null || true
log "✓ Clean slate"

# ─── Step 5: Build & Start Services ───────────────────────────
log "Building Docker images (this may take a few minutes on first run)..."
$DOCKER_COMPOSE build --no-cache

log "Starting services..."
$DOCKER_COMPOSE up -d

# ─── Step 6: Wait for Services ────────────────────────────────
log "Waiting for services to be ready..."

# Wait for PostgreSQL
echo -n "  PostgreSQL: "
for i in $(seq 1 30); do
    if $DOCKER_COMPOSE exec -T postgres pg_isready -U resumeforge >/dev/null 2>&1; then
        echo -e "${GREEN}ready${NC}"
        break
    fi
    echo -n "."
    sleep 2
done

# Wait for Redis
echo -n "  Redis: "
for i in $(seq 1 15); do
    if $DOCKER_COMPOSE exec -T redis redis-cli -a localredis2024!secure ping >/dev/null 2>&1; then
        echo -e "${GREEN}ready${NC}"
        break
    fi
    echo -n "."
    sleep 1
done

# Wait for Backend
echo -n "  Backend API: "
for i in $(seq 1 30); do
    if curl -sf http://localhost:8000/api/health >/dev/null 2>&1; then
        echo -e "${GREEN}ready${NC}"
        break
    fi
    echo -n "."
    sleep 2
done

# Wait for Frontend
echo -n "  Frontend: "
for i in $(seq 1 45); do
    if curl -sf http://localhost:3000 >/dev/null 2>&1; then
        echo -e "${GREEN}ready${NC}"
        break
    fi
    echo -n "."
    sleep 2
done

# ─── Step 7: Health Check ─────────────────────────────────────
log "Running health checks..."

API_HEALTH=$(curl -sf http://localhost:8000/api/health 2>/dev/null || echo '{"status":"error"}')
if echo "$API_HEALTH" | grep -q "healthy"; then
    log "✓ Backend API is healthy"
else
    warn "Backend API health check failed. Check logs: $DOCKER_COMPOSE logs backend"
fi

if curl -sf http://localhost:3000 >/dev/null 2>&1; then
    log "✓ Frontend is serving"
else
    warn "Frontend health check failed. Check logs: $DOCKER_COMPOSE logs frontend"
fi

# ─── Step 8: Display Summary ──────────────────────────────────
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║           🚀 ResumeForge is Running!             ║${NC}"
echo -e "${CYAN}╠══════════════════════════════════════════════════╣${NC}"
echo -e "${CYAN}║                                                  ║${NC}"
echo -e "${CYAN}║${NC}  Frontend:    ${GREEN}http://localhost:3000${NC}               ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  Backend API: ${GREEN}http://localhost:8000${NC}               ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  API Docs:    ${GREEN}http://localhost:8000/api/docs${NC}      ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  Admin:       ${GREEN}maord2000@gmail.com${NC}                ${CYAN}║${NC}"
echo -e "${CYAN}║                                                  ║${NC}"
echo -e "${CYAN}╠══════════════════════════════════════════════════╣${NC}"
echo -e "${CYAN}║${NC}  Useful Commands:                                ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  View logs:     ${YELLOW}$DOCKER_COMPOSE logs -f${NC}        ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  Stop:          ${YELLOW}$DOCKER_COMPOSE down${NC}            ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  Restart:       ${YELLOW}$DOCKER_COMPOSE restart${NC}         ${CYAN}║${NC}"
echo -e "${CYAN}║${NC}  Rebuild:       ${YELLOW}$DOCKER_COMPOSE up -d --build${NC}   ${CYAN}║${NC}"
echo -e "${CYAN}║                                                  ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════╝${NC}"
echo ""
log "Happy resume building! 🎉"
