from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """
    Extended user profile model.
    Add additional fields as needed for your application.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email_notifications = models.BooleanField(
        default=True,
        help_text="Receive email notifications for job completion"
    )
    timezone = models.CharField(
        max_length=50,
        default='UTC',
        help_text="User's preferred timezone"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"