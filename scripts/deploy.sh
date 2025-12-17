#!/bin/bash
# Domain configuration and SSL setup for onedgi.xyz

set -e

DOMAIN="onedgi.xyz"
EMAIL="your-email@example.com"  # Change this to your email
DOCKER_COMPOSE_FILE="docker-compose.yml"

echo "🚀 Restaurant Recommendation System - Domain Deployment Setup"
echo "=================================================="
echo "Domain: $DOMAIN"
echo "Email: $EMAIL"
echo ""

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p certbot/conf certbot/www ssl data

# Update environment variables
echo "🔧 Configuring environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file from .env.example"
else
    echo "✅ .env file already exists"
fi

# Update nginx config with your domain
echo "📝 Updating nginx configuration..."
sed -i.bak "s/onedgi.xyz/$DOMAIN/g" nginx.conf

# Initialize Let's Encrypt certificate
echo "🔐 Setting up SSL certificate with Let's Encrypt..."
docker-compose run --rm certbot certonly \
    --webroot \
    -w /var/www/certbot \
    --email "$EMAIL" \
    -d "$DOMAIN" \
    -d "www.$DOMAIN" \
    --agree-tos \
    --non-interactive \
    --keep-until-expiring

# Build Docker images
echo "🐳 Building Docker images..."
docker-compose build

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check health
echo "🏥 Checking service health..."
if curl -s https://$DOMAIN/health > /dev/null; then
    echo "✅ Backend health check passed"
else
    echo "⚠️  Health check pending - services may still be starting"
fi

# Display information
echo ""
echo "✅ Deployment Complete!"
echo "=================================================="
echo "🌐 Frontend: https://$DOMAIN"
echo "🔌 API: https://$DOMAIN/api"
echo "📊 Swagger Docs: https://$DOMAIN/api/docs"
echo "📚 ReDoc Docs: https://$DOMAIN/api/redoc"
echo ""
echo "📋 Useful commands:"
echo "  - View logs: docker-compose logs -f"
echo "  - Stop services: docker-compose down"
echo "  - Restart services: docker-compose restart"
echo "  - Renew SSL: docker-compose run --rm certbot renew"
echo ""
echo "✨ System is now running on https://$DOMAIN"
