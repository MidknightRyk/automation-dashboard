# Automation Dashboard

A Django-based automation dashboard that allows users to create and manage various types of automation jobs including quote fetching, web scraping, and CSV analysis. Features user authentication, anonymous job support, and asynchronous task processing with Celery.

## Features

- **User Authentication**: Optional user registration and login with anonymous job support
- **Multiple Job Types**: 
  - Quote fetcher (random inspirational quotes)
  - Web scraper (news headlines)
  - CSV/Excel analyzer
- **Async Processing**: Celery-powered background job execution
- **Email Notifications**: Automatic email alerts for job completion (for logged-in users)
- **Session Management**: Anonymous jobs stored in browser sessions with migration option
- **Dashboard**: Comprehensive job monitoring and statistics
- **Responsive UI**: Bootstrap-powered responsive interface

## Quick Start

### Prerequisites

- Python 3.8+
- Redis server (for Celery)
- Virtual environment (recommended)

### Installation

1. **Clone and navigate to the project:**
   ```bash
   cd automation-dashboard
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run database migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser (optional):**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start Redis server:**
   ```bash
   redis-server
   ```

8. **Start Celery worker (in a new terminal):**
   ```bash
   celery -A automation_dashboard worker --loglevel=info
   ```

9. **Start Django development server:**
   ```bash
   python manage.py runserver
   ```

10. **Visit the application:**
    Open http://localhost:8000 in your browser

## Project Structure

```
automation_dashboard/
├── automation_dashboard/          # Main Django project
│   ├── __init__.py
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Main URL configuration
│   ├── celery.py                 # Celery configuration
│   ├── wsgi.py
│   └── asgi.py
├── jobs/                         # Jobs app
│   ├── models.py                 # Job and JobStats models
│   ├── views.py                  # Dashboard and job management views
│   ├── forms.py                  # Job creation and filter forms
│   ├── tasks.py                  # Celery tasks (STUBS - implement your logic)
│   ├── urls.py                   # Jobs URL patterns
│   └── admin.py                  # Django admin configuration
├── accounts/                     # User authentication app
│   ├── models.py                 # UserProfile model
│   ├── views.py                  # Login, register, profile views
│   ├── forms.py                  # Authentication forms
│   ├── urls.py                   # Accounts URL patterns
│   └── admin.py
├── templates/                    # HTML templates
│   ├── base.html                 # Base template with navigation
│   ├── jobs/                     # Job-related templates
│   │   ├── dashboard.html        # Main dashboard
│   │   ├── create_job.html       # Job creation form
│   │   └── job_detail.html       # Job details and results
│   └── accounts/                 # Authentication templates
│       ├── login.html
│       ├── register.html
│       └── profile.html
├── static/                       # Static files (CSS, JS, images)
├── media/                        # User uploads (created automatically)
├── requirements.txt              # Python dependencies
├── manage.py                     # Django management script
├── .env.example                  # Environment variables template
└── README.md                     # This file
```

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

- `SECRET_KEY`: Django secret key
- `DEBUG`: Development mode (True/False)
- `REDIS_URL`: Redis connection URL
- `EMAIL_*`: Email configuration for notifications
- Database settings (SQLite used by default)

### Job Task Implementation

The project includes stub implementations for each job type in `jobs/tasks.py`. Customize these functions:

1. **Quote Job (`execute_quote_job`)**:
   - Fetches random quotes from public APIs
   - Current stub uses quotegarden.io API
   - Customize the API endpoint and response parsing

2. **Scraper Job (`execute_scraper_job`)**:
   - Scrapes headlines from news websites
   - Current stub targets BBC News
   - Update selectors and target sites as needed
   - **Important**: Respect robots.txt and rate limits

3. **CSV Job (`execute_csv_job`)**:
   - Analyzes uploaded CSV/Excel files
   - Provides basic statistics and summaries
   - Extend with custom analysis logic

### Email Notifications

Configure email settings in `.env`:
- For development: Use `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`
- For production: Configure SMTP settings

## Usage

### Anonymous Users
- Can create and manage jobs using browser sessions
- Jobs are stored temporarily and linked to session
- Option to migrate jobs when registering/logging in

### Authenticated Users
- Persistent job storage linked to user account
- Email notifications for job completion
- Profile management and job statistics
- Can migrate anonymous jobs from previous sessions

### Job Types

1. **Quote Jobs**: Fetch inspirational quotes
2. **Scraper Jobs**: Extract headlines from websites
3. **CSV Jobs**: Upload and analyze data files

## Deployment

### Production Settings

1. **Environment**:
   - Set `DEBUG=False`
   - Configure proper `SECRET_KEY`
   - Set up PostgreSQL database
   - Configure Redis for production

2. **Static Files**:
   ```bash
   python manage.py collectstatic
   ```

3. **Web Server**:
   - Use Gunicorn with Nginx
   - Configure proper ALLOWED_HOSTS

4. **Celery**:
   - Use supervisor or systemd for process management
   - Set up Celery beat for periodic tasks (optional)

### Docker Deployment (Optional)

Create `Dockerfile` and `docker-compose.yml` for containerized deployment.

## Development

### Adding New Job Types

1. **Update Model**:
   - Add new choice to `Job.JOB_TYPE_CHOICES` in `jobs/models.py`

2. **Create Task**:
   - Add new task function in `jobs/tasks.py`
   - Follow the existing pattern for error handling and notifications

3. **Update Views**:
   - Modify `create_job` view in `jobs/views.py` to handle new job type

4. **Update Templates**:
   - Add job type instructions in `create_job.html`
   - Update result display in `job_detail.html`

### Testing

Create tests in `jobs/tests.py` and `accounts/tests.py`:

```bash
python manage.py test
```

### API Endpoints

- `GET /api/job/<id>/status/`: Check job status
- `GET /api/stats/`: Get dashboard statistics

## Troubleshooting

### Common Issues

1. **Celery tasks not executing**:
   - Ensure Redis is running
   - Check Celery worker logs
   - Verify task imports

2. **File upload issues**:
   - Check MEDIA_ROOT configuration
   - Ensure directory permissions

3. **Email not sending**:
   - Verify email configuration
   - Check spam folders
   - Test with console backend first

### Logs

Check Django and Celery logs for debugging:
- Django: Check console output
- Celery: Worker logs show task execution details

## License

This project is open source. Customize and extend as needed for your use case.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## TODO

- [ ] Implement full scraping logic with multiple sources
- [ ] Add job scheduling with django-celery-beat
- [ ] Create job templates/presets
- [ ] Add bulk operations (delete multiple jobs)
- [ ] Implement job result caching
- [ ] Add API authentication for external integrations
- [ ] Create mobile-responsive improvements
- [ ] Add job result export (PDF, Excel)
- [ ] Implement job queues and priorities