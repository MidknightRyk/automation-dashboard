from django import forms
from django.contrib.auth.models import User
from .models import Job


class JobCreationForm(forms.ModelForm):
    """
    Form for creating new automation jobs.
    Handles different job types and their specific requirements.
    """
    
    class Meta:
        model = Job
        fields = ['name', 'job_type', 'description', 'file_upload']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter a name for your job'
            }),
            'job_type': forms.Select(attrs={
                'class': 'form-control',
                'id': 'job-type-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional: Enter job description or parameters'
            }),
            'file_upload': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.csv,.xlsx,.xls'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make file upload required only for CSV jobs
        self.fields['file_upload'].required = False
        
        # Add help text for different job types
        self.fields['job_type'].help_text = """
        - Quote: Fetch a random inspirational quote
        - Scraper: Extract headlines from a news website
        - CSV: Parse and analyze a CSV or Excel file
        """
    
    def clean(self):
        cleaned_data = super().clean()
        job_type = cleaned_data.get('job_type')
        file_upload = cleaned_data.get('file_upload')
        
        # Validate file upload for CSV jobs
        if job_type == 'CSV' and not file_upload:
            raise forms.ValidationError(
                "File upload is required for CSV/Excel jobs."
            )
        
        # Validate file type for CSV jobs
        if file_upload and job_type == 'CSV':
            allowed_extensions = ['.csv', '.xlsx', '.xls']
            file_name = file_upload.name.lower()
            if not any(file_name.endswith(ext) for ext in allowed_extensions):
                raise forms.ValidationError(
                    "Please upload a valid CSV or Excel file (.csv, .xlsx, .xls)."
                )
        
        return cleaned_data


class JobFilterForm(forms.Form):
    """
    Form for filtering jobs on the dashboard.
    """
    
    STATUS_CHOICES = [
        ('', 'All Statuses'),
    ] + Job.STATUS_CHOICES
    
    JOB_TYPE_CHOICES = [
        ('', 'All Types'),
    ] + Job.JOB_TYPE_CHOICES
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    job_type = forms.ChoiceField(
        choices=JOB_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by job name...'
        })
    )


class AnonymousJobMigrationForm(forms.Form):
    """
    Form to handle migration of anonymous jobs to a user account.
    """
    migrate_jobs = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Migrate my anonymous jobs to this account"
    )