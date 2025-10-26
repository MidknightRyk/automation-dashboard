@echo off
REM Development setup script for Automation Dashboard (Windows)
REM Run this script to set up the development environment

echo 🚀 Setting up Automation Dashboard Development Environment
echo ==========================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Copy environment file
if not exist .env (
    echo 📄 Creating environment file...
    copy .env.example .env
    echo ✏️  Please edit .env file with your configuration
)

REM Run migrations
echo 🗄️  Running database migrations...
python manage.py makemigrations accounts
python manage.py makemigrations jobs
python manage.py migrate

REM Create superuser prompt
set /p response="👤 Would you like to create a superuser account? (y/n): "
if /i "%response%"=="y" (
    python manage.py createsuperuser
)

REM Collect static files
echo 🎨 Collecting static files...
python manage.py collectstatic --noinput

echo.
echo ✅ Setup completed successfully!
echo.
echo To start the development server:
echo 1. Start Redis: redis-server (or use Windows Redis service)
echo 2. Start Celery worker: celery -A automation_dashboard worker --loglevel=info
echo 3. Start Django server: python manage.py runserver
echo.
echo Then visit: http://localhost:8000
pause