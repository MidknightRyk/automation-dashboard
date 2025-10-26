from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Job(models.Model):
    """
    Job model to store automation tasks.
    
    Fields:
    - user: nullable ForeignKey to User (for logged-in users)
    - name: human-readable name for the job
    - job_type: type of automation task
    - status: current status of the job
    - created_at: timestamp when job was created
    - updated_at: timestamp when job was last updated
    - result: JSON field to store job results
    - session_key: for anonymous users to link jobs to sessions
    """
    
    JOB_TYPE_CHOICES = [
        ('QUOTE', 'Random Quote Fetcher'),
        ('SCRAPER', 'Website Scraper'),
        ('CSV', 'CSV/Excel Parser'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('RUNNING', 'Running'),
        ('DONE', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text="User who created the job. Null for anonymous jobs."
    )
    name = models.CharField(
        max_length=255,
        help_text="Human-readable name for the job"
    )
    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES,
        help_text="Type of automation task"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        help_text="Current status of the job"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    result = models.JSONField(
        default=dict,
        blank=True,
        help_text="JSON field to store job results and metadata"
    )
    session_key = models.CharField(
        max_length=40,
        null=True,
        blank=True,
        help_text="Session key for anonymous users"
    )
    
    # Additional fields for specific job types
    description = models.TextField(
        blank=True,
        help_text="Optional description or parameters for the job"
    )
    file_upload = models.FileField(
        upload_to='job_files/',
        null=True,
        blank=True,
        help_text="File upload for CSV/Excel jobs"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['session_key', 'status']),
            models.Index(fields=['job_type', 'status']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_job_type_display()}) - {self.get_status_display()}"
    
    def get_owner_display(self):
        """Get a display name for the job owner"""
        if self.user:
            return self.user.username
        return "Anonymous"
    
    def is_completed(self):
        """Check if job is in a completed state"""
        return self.status in ['DONE', 'FAILED']
    
    def is_active(self):
        """Check if job is currently being processed"""
        return self.status in ['PENDING', 'RUNNING']


class JobStats(models.Model):
    """
    Model to store dashboard statistics.
    This can be updated periodically or calculated on-demand.
    """
    date = models.DateField(default=timezone.now)
    total_jobs = models.IntegerField(default=0)
    completed_jobs = models.IntegerField(default=0)
    failed_jobs = models.IntegerField(default=0)
    quote_jobs = models.IntegerField(default=0)
    scraper_jobs = models.IntegerField(default=0)
    csv_jobs = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['date']
    
    def __str__(self):
        return f"Stats for {self.date}: {self.total_jobs} total jobs"