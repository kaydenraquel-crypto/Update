#!/bin/bash
# SuperNova Web Deployment Script
# Deploys the web platform using free/cheap hosting services

set -e

echo "🌟 SuperNova Web Deployment Script"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if required tools are installed
check_requirements() {
    echo -e "${BLUE}Checking requirements...${NC}"

    if ! command -v node &> /dev/null; then
        echo -e "${RED}Node.js is required but not installed${NC}"
        exit 1
    fi

    if ! command -v npm &> /dev/null; then
        echo -e "${RED}npm is required but not installed${NC}"
        exit 1
    fi

    if ! command -v git &> /dev/null; then
        echo -e "${RED}git is required but not installed${NC}"
        exit 1
    fi

    echo -e "${GREEN}✓ All requirements met${NC}"
}

# Build frontend
build_frontend() {
    echo -e "${BLUE}Building React frontend...${NC}"
    cd frontend

    # Install dependencies
    npm install

    # Build for production
    npm run build

    echo -e "${GREEN}✓ Frontend built successfully${NC}"
    cd ..
}

# Deploy to Vercel (Frontend)
deploy_frontend() {
    echo -e "${BLUE}Deploying frontend to Vercel...${NC}"

    cd frontend

    # Install Vercel CLI if not present
    if ! command -v vercel &> /dev/null; then
        npm install -g vercel
    fi

    # Deploy to Vercel
    vercel --prod

    echo -e "${GREEN}✓ Frontend deployed to Vercel${NC}"
    cd ..
}

# Deploy backend to Railway
deploy_backend() {
    echo -e "${BLUE}Deploying backend to Railway...${NC}"

    cd backend

    # Install Railway CLI if not present
    if ! command -v railway &> /dev/null; then
        npm install -g @railway/cli
    fi

    # Login to Railway (user will need to authenticate)
    echo -e "${YELLOW}Please login to Railway when prompted${NC}"
    railway login

    # Create new project
    railway project:new supernova-ai-backend

    # Add environment variables
    echo -e "${YELLOW}Setting up environment variables...${NC}"
    railway variables:set NODE_ENV=production
    railway variables:set PORT=8000
    railway variables:set JWT_SECRET="$(openssl rand -base64 32)"

    # Deploy
    railway up

    echo -e "${GREEN}✓ Backend deployed to Railway${NC}"
    cd ..
}

# Setup domain (optional)
setup_domain() {
    echo -e "${BLUE}Domain setup...${NC}"
    echo -e "${YELLOW}Manual step: Purchase domain from Namecheap/GoDaddy${NC}"
    echo -e "${YELLOW}1. Go to https://www.namecheap.com${NC}"
    echo -e "${YELLOW}2. Search for 'supernovaai.com' or similar${NC}"
    echo -e "${YELLOW}3. Purchase for ~\$15/year${NC}"
    echo -e "${YELLOW}4. Point DNS to Vercel/Railway as instructed${NC}"
}

# Setup monitoring
setup_monitoring() {
    echo -e "${BLUE}Setting up monitoring...${NC}"

    # Create simple health check script
    cat > health-check.js << 'EOF'
const axios = require('axios');

const checkHealth = async () => {
    try {
        const response = await axios.get(process.env.API_URL + '/health');
        console.log('✓ Backend healthy:', response.data.status);
    } catch (error) {
        console.error('✗ Backend unhealthy:', error.message);
    }

    try {
        const response = await axios.get(process.env.FRONTEND_URL);
        console.log('✓ Frontend healthy');
    } catch (error) {
        console.error('✗ Frontend unhealthy:', error.message);
    }
};

checkHealth();
EOF

    echo -e "${GREEN}✓ Health check script created${NC}"
    echo -e "${YELLOW}Set up cron job to run this every 5 minutes${NC}"
}

# Setup analytics
setup_analytics() {
    echo -e "${BLUE}Setting up analytics...${NC}"
    echo -e "${YELLOW}Manual step: Set up Google Analytics${NC}"
    echo -e "${YELLOW}1. Go to https://analytics.google.com${NC}"
    echo -e "${YELLOW}2. Create new property for SuperNova AI${NC}"
    echo -e "${YELLOW}3. Add tracking code to React app${NC}"
    echo -e "${YELLOW}4. Track: signups, conversions, usage${NC}"
}

# Create environment file template
create_env_template() {
    echo -e "${BLUE}Creating environment file template...${NC}"

    cat > .env.production << 'EOF'
# SuperNova AI Production Environment
# Copy this to .env and fill in your values

# Backend Configuration
NODE_ENV=production
PORT=8000
DATABASE_URL=postgresql://user:password@host:port/database
REDIS_URL=redis://host:port

# Authentication
JWT_SECRET=your-super-secret-jwt-key-here

# Payment Processing
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...

# AI Services (use your existing keys)
CLAUDE_API_KEY=your-claude-api-key
FINGPT_API_KEY=your-fingpt-key
REMOTE_FINGPT_URL=http://your-fingpt-server:8003

# Desktop App Compatibility
DESKTOP_API_KEY=your-desktop-app-api-key

# External APIs
ALPHA_VANTAGE_KEY=your-alpha-vantage-key
POLYGON_API_KEY=your-polygon-key

# Frontend Configuration (for build)
REACT_APP_API_BASE=https://your-backend-domain.railway.app
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_live_...
REACT_APP_GA_TRACKING_ID=G-XXXXXXXXXX
EOF

    echo -e "${GREEN}✓ Environment template created${NC}"
    echo -e "${YELLOW}Edit .env.production with your actual values${NC}"
}

# Cost breakdown
show_costs() {
    echo -e "${BLUE}💰 Monthly Cost Breakdown:${NC}"
    echo "=================================="
    echo "Vercel (Frontend):        $0 (Free tier)"
    echo "Railway (Backend):        $5-20 (Usage-based)"
    echo "PostgreSQL (Railway):     $0 (Free tier)"
    echo "Redis (Upstash):          $0 (Free tier)"
    echo "Domain (Namecheap):       $1.25/month ($15/year)"
    echo "SSL Certificate:          $0 (Let's Encrypt/Vercel)"
    echo "Monitoring:               $0 (Basic health checks)"
    echo "=================================="
    echo -e "${GREEN}Total: ~$7-22/month${NC}"
    echo ""
    echo -e "${YELLOW}Revenue target: $500/month (18 Web Pro subscribers)${NC}"
    echo -e "${GREEN}Break-even: ~4% conversion rate needed${NC}"
}

# Main deployment flow
main() {
    echo -e "${BLUE}Starting SuperNova AI deployment...${NC}"

    check_requirements
    create_env_template

    echo ""
    echo -e "${YELLOW}Choose deployment option:${NC}"
    echo "1. Full deployment (Frontend + Backend)"
    echo "2. Frontend only (Vercel)"
    echo "3. Backend only (Railway)"
    echo "4. Setup guides only"
    echo "5. Show costs"

    read -p "Enter choice (1-5): " choice

    case $choice in
        1)
            build_frontend
            deploy_frontend
            deploy_backend
            setup_monitoring
            setup_analytics
            setup_domain
            show_costs
            ;;
        2)
            build_frontend
            deploy_frontend
            ;;
        3)
            deploy_backend
            ;;
        4)
            setup_monitoring
            setup_analytics
            setup_domain
            ;;
        5)
            show_costs
            ;;
        *)
            echo -e "${RED}Invalid choice${NC}"
            exit 1
            ;;
    esac

    echo ""
    echo -e "${GREEN}🎉 SuperNova AI deployment complete!${NC}"
    echo -e "${BLUE}Next steps:${NC}"
    echo "1. Update environment variables with your API keys"
    echo "2. Test the deployed application"
    echo "3. Set up payment processing in Stripe dashboard"
    echo "4. Configure your domain DNS"
    echo "5. Launch marketing campaign!"
    echo ""
    echo -e "${YELLOW}🚀 Ready to kill Bloomberg Terminal!${NC}"
}

# Run main function
main "$@"