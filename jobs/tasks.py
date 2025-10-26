"""
Celery tasks for automation jobs.

This module contains all the async tasks that can be executed by Celery workers.
Each task corresponds to a job type defined in the Job model.

TODO: Implement full logic for each task type
TODO: Add error handling and retries
TODO: Add email notifications for completed jobs
"""

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
import requests
import json
import pandas as pd
from bs4 import BeautifulSoup
import time
import logging

from .models import Job

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def execute_quote_job(self, job_id):
    """
    Task to fetch a random quote from a public API.
    
    This is a stub implementation - you can customize the quote source
    and add more sophisticated quote fetching logic.
    """
    try:
        job = Job.objects.get(id=job_id)
        job.status = 'RUNNING'
        job.save()
        
        # TODO: Implement quote fetching logic
        # Example API endpoints you could use:
        # - https://api.quotegarden.io/api/v3/quotes/random
        # - https://quotable.io/random
        # - https://api.adviceslip.com/advice
        
        # Placeholder implementation
        response = requests.get('https://api.quotegarden.io/api/v3/quotes/random', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            quote_data = {
                'quote': data.get('data', {}).get('quoteText', 'No quote available'),
                'author': data.get('data', {}).get('quoteAuthor', 'Unknown'),
                'genre': data.get('data', {}).get('quoteGenre', 'General'),
                'fetched_at': time.time()
            }
            
            job.result = quote_data
            job.status = 'DONE'
            job.save()
            
            # Send email notification if user is logged in
            if job.user and job.user.email:
                send_job_completion_email(job.user, job, 'Quote fetched successfully!')
            
            return quote_data
        else:
            raise Exception(f"API request failed with status {response.status_code}")
            
    except Exception as exc:
        logger.error(f"Quote job {job_id} failed: {str(exc)}")
        
        job = Job.objects.get(id=job_id)
        job.status = 'FAILED'
        job.result = {'error': str(exc), 'failed_at': time.time()}
        job.save()
        
        # Send failure notification
        if job.user and job.user.email:
            send_job_completion_email(job.user, job, f'Job failed: {str(exc)}')
        
        # Retry logic
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying quote job {job_id} (attempt {self.request.retries + 1})")
            raise self.retry(countdown=60 * (self.request.retries + 1))
        
        raise exc


@shared_task(bind=True, max_retries=3)
def execute_scraper_job(self, job_id):
    """
    Task to scrape headlines from a public website.
    
    This is a stub implementation - customize the scraping logic
    based on your needs and target websites.
    """
    try:
        job = Job.objects.get(id=job_id)
        job.status = 'RUNNING'
        job.save()
        
        # TODO: Implement web scraping logic
        # Example websites you could scrape:
        # - News websites (ensure you respect robots.txt)
        # - Public APIs that return HTML
        # - RSS feeds
        
        # Placeholder implementation - scraping example headlines
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Example: scraping BBC news headlines (replace with your target)
        response = requests.get('https://www.bbc.com/news', headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # This is a placeholder selector - update based on actual website structure
            headlines = []
            for headline_element in soup.find_all('h3', class_='gs-c-promo-heading__title')[:10]:
                headlines.append(headline_element.get_text().strip())
            
            scraper_data = {
                'headlines': headlines,
                'total_headlines': len(headlines),
                'source': 'BBC News',
                'scraped_at': time.time()
            }
            
            job.result = scraper_data
            job.status = 'DONE'
            job.save()
            
            # Send email notification
            if job.user and job.user.email:
                send_job_completion_email(job.user, job, f'Scraped {len(headlines)} headlines successfully!')
            
            return scraper_data
        else:
            raise Exception(f"Website request failed with status {response.status_code}")
            
    except Exception as exc:
        logger.error(f"Scraper job {job_id} failed: {str(exc)}")
        
        job = Job.objects.get(id=job_id)
        job.status = 'FAILED'
        job.result = {'error': str(exc), 'failed_at': time.time()}
        job.save()
        
        # Send failure notification
        if job.user and job.user.email:
            send_job_completion_email(job.user, job, f'Scraping job failed: {str(exc)}')
        
        # Retry logic
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying scraper job {job_id} (attempt {self.request.retries + 1})")
            raise self.retry(countdown=60 * (self.request.retries + 1))
        
        raise exc


@shared_task(bind=True, max_retries=3)
def execute_csv_job(self, job_id):
    """
    Task to parse and analyze a CSV or Excel file.
    
    This is a stub implementation - customize the analysis logic
    based on your specific requirements.
    """
    try:
        job = Job.objects.get(id=job_id)
        job.status = 'RUNNING'
        job.save()
        
        if not job.file_upload:
            raise Exception("No file uploaded for CSV job")
        
        # TODO: Implement CSV/Excel parsing and analysis logic
        file_path = job.file_upload.path
        file_extension = file_path.lower().split('.')[-1]
        
        # Read the file based on extension
        if file_extension == 'csv':
            df = pd.read_csv(file_path)
        elif file_extension in ['xlsx', 'xls']:
            df = pd.read_excel(file_path)
        else:
            raise Exception(f"Unsupported file format: {file_extension}")
        
        # Basic analysis
        analysis_data = {
            'file_name': job.file_upload.name,
            'file_size': job.file_upload.size,
            'rows': len(df),
            'columns': len(df.columns),
            'column_names': df.columns.tolist(),
            'data_types': df.dtypes.astype(str).to_dict(),
            'null_counts': df.isnull().sum().to_dict(),
            'numeric_summary': {},
            'analyzed_at': time.time()
        }
        
        # Add summary statistics for numeric columns
        numeric_columns = df.select_dtypes(include=['number']).columns
        for col in numeric_columns:
            analysis_data['numeric_summary'][col] = {
                'mean': float(df[col].mean()) if not df[col].isna().all() else None,
                'median': float(df[col].median()) if not df[col].isna().all() else None,
                'std': float(df[col].std()) if not df[col].isna().all() else None,
                'min': float(df[col].min()) if not df[col].isna().all() else None,
                'max': float(df[col].max()) if not df[col].isna().all() else None
            }
        
        # Sample data (first 5 rows)
        analysis_data['sample_data'] = df.head().to_dict('records')
        
        job.result = analysis_data
        job.status = 'DONE'
        job.save()
        
        # Send email notification
        if job.user and job.user.email:
            send_job_completion_email(
                job.user, 
                job, 
                f'CSV analysis completed! Found {len(df)} rows and {len(df.columns)} columns.'
            )
        
        return analysis_data
        
    except Exception as exc:
        logger.error(f"CSV job {job_id} failed: {str(exc)}")
        
        job = Job.objects.get(id=job_id)
        job.status = 'FAILED'
        job.result = {'error': str(exc), 'failed_at': time.time()}
        job.save()
        
        # Send failure notification
        if job.user and job.user.email:
            send_job_completion_email(job.user, job, f'CSV analysis failed: {str(exc)}')
        
        # Retry logic
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying CSV job {job_id} (attempt {self.request.retries + 1})")
            raise self.retry(countdown=60 * (self.request.retries + 1))
        
        raise exc


def send_job_completion_email(user, job, message):
    """
    Helper function to send email notifications for job completion.
    
    TODO: Customize email templates and styling
    TODO: Add more detailed job information in emails
    """
    if not user.email:
        return
    
    subject = f"Job '{job.name}' - {job.get_status_display()}"
    
    email_body = f"""
    Hello {user.first_name or user.username},
    
    Your automation job has completed:
    
    Job Name: {job.name}
    Job Type: {job.get_job_type_display()}
    Status: {job.get_status_display()}
    Message: {message}
    
    You can view the full details at: {settings.SITE_URL}/job/{job.id}/
    
    Best regards,
    Automation Dashboard Team
    """
    
    try:
        send_mail(
            subject=subject,
            message=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        logger.info(f"Email sent to {user.email} for job {job.id}")
    except Exception as e:
        logger.error(f"Failed to send email to {user.email} for job {job.id}: {str(e)}")


# TODO: Add periodic tasks for cleanup, statistics generation, etc.
# @periodic_task(run_every=crontab(hour=0, minute=0))  # Daily at midnight
# def cleanup_old_jobs():
#     """Clean up old completed jobs"""
#     pass

# @periodic_task(run_every=crontab(minute=0))  # Every hour
# def update_job_stats():
#     """Update job statistics"""
#     pass