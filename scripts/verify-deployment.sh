#!/bin/bash
# Verification script for Cloudflare Tunnel deployment

DOMAIN="onedgi.xyz"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🔍 Verifying Cloudflare Tunnel Deployment for $DOMAIN"
echo "======================================================"
echo ""

# Check 1: cloudflared installed
echo -n "✓ Checking cloudflared installation... "
if command -v cloudflared &> /dev/null; then
    echo -e "${GREEN}OK${NC}"
    cloudflared --version | head -1
else
    echo -e "${RED}FAILED${NC}"
    echo "  Install: brew install cloudflare/cloudflare/cloudflared"
fi
echo ""

# Check 2: Backend service
echo -n "✓ Checking backend API (port 8000)... "
if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
    curl -s http://localhost:8000/api/health | head -c 100
    echo ""
else
    echo -e "${RED}FAILED${NC}"
    echo "  Make sure backend is running: python -m uvicorn api:app --host 0.0.0.0 --port 8000"
fi
echo ""

# Check 3: Frontend service
echo -n "✓ Checking frontend (port 3000)... "
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}FAILED${NC}"
    echo "  Make sure frontend is running: cd frontend && npm run dev"
fi
echo ""

# Check 4: Tunnel credentials
echo -n "✓ Checking tunnel credentials... "
if [ -f ~/.cloudflare-warp/cert.pem ]; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}MISSING${NC}"
    echo "  Run: ./setup-cloudflare-tunnel.sh"
fi
echo ""

# Check 5: Tunnel config
echo -n "✓ Checking tunnel configuration... "
if [ -f .cloudflare/config.yml ]; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}MISSING${NC}"
    echo "  Configuration file not found"
fi
echo ""

# Check 6: DNS records (optional - requires internet)
echo -n "✓ Checking DNS records... "
if command -v nslookup &> /dev/null; then
    if nslookup $DOMAIN 2>/dev/null | grep -q "Name:"; then
        echo -e "${GREEN}OK${NC}"
    else
        echo -e "${YELLOW}PENDING${NC}"
        echo "  DNS may not have propagated yet (5-10 min)"
    fi
else
    echo -e "${YELLOW}SKIPPED${NC}"
    echo "  nslookup not available"
fi
echo ""

# Check 7: HTTPS accessibility
echo -n "✓ Checking HTTPS access to $DOMAIN... "
if curl -s -I https://$DOMAIN 2>/dev/null | grep -q "HTTP"; then
    echo -e "${GREEN}OK${NC}"
    curl -s -I https://$DOMAIN 2>/dev/null | head -1
else
    echo -e "${YELLOW}PENDING${NC}"
    echo "  Site may not be accessible yet (DNS propagation)"
fi
echo ""

# Check 8: SSL certificate
echo -n "✓ Checking SSL certificate... "
if echo | openssl s_client -connect $DOMAIN:443 2>/dev/null | openssl x509 -noout -dates 2>/dev/null; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${YELLOW}PENDING${NC}"
    echo "  Certificate not yet available"
fi
echo ""

# Summary
echo "======================================================"
echo "📋 Deployment Summary"
echo "======================================================"
echo ""
echo "Backend API:     http://localhost:8000"
echo "Frontend:        http://localhost:3000"
echo "Domain:          https://$DOMAIN"
echo "API Docs:        https://$DOMAIN/api/docs"
echo ""

# Check if everything is running
if curl -s http://localhost:8000/api/health > /dev/null 2>&1 && \
   curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ All local services are running!${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Verify tunnel is running: ./run-cloudflare-tunnel.sh"
    echo "  2. Wait 5-10 minutes for DNS propagation"
    echo "  3. Visit: https://$DOMAIN"
else
    echo -e "${YELLOW}⚠️  Some services are not running${NC}"
    echo ""
    echo "Start services in separate terminals:"
    echo "  Terminal 1: python -m uvicorn api:app --host 0.0.0.0 --port 8000"
    echo "  Terminal 2: cd frontend && npm run dev"
    echo "  Terminal 3: ./run-cloudflare-tunnel.sh"
fi

echo ""
echo "======================================================"
