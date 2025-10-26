#!/bin/bash

# Development setup script for Automation Dashboard
# Run this script to set up the development environment

echo "🚀 Setting up Automation Dashboard Development Environment"
echo "=========================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if Redis is available
if ! command -v redis-server &> /dev/null; then
    echo "⚠️  Redis is not installed. Please install Redis server."
    echo "   Ubuntu/Debian: sudo apt-get install redis-server"
    echo "   macOS: brew install redis"
    echo "   Windows: Download from https://redis.io/download"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Copy environment file
if [ ! -f .env ]; then
    echo "📄 Creating environment file..."
    cp .env.example .env
    echo "✏️  Please edit .env file with your configuration"
fi

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py makemigrations accounts
python manage.py makemigrations jobs
python manage.py migrate

# Create superuser prompt
echo "👤 Would you like to create a superuser account? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    python manage.py createsuperuser
fi

# Collect static files
echo "🎨 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "To start the development server:"
echo "1. Start Redis: redis-server"
echo "2. Start Celery worker: celery -A automation_dashboard worker --loglevel=info"
echo "3. Start Django server: python manage.py runserver"
echo ""
echo "Then visit: http://localhost:8000"