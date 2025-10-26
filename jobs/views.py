from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Job, JobStats
from .forms import JobCreationForm, JobFilterForm, AnonymousJobMigrationForm
# from .tasks import execute_quote_job, execute_scraper_job, execute_csv_job


def dashboard(request):
    """
    Main dashboard view showing jobs and statistics.
    Handles both authenticated and anonymous users.
    """
    # Get filter parameters
    filter_form = JobFilterForm(request.GET)
    
    # Base queryset - include both user jobs and anonymous jobs for current session
    if request.user.is_authenticated:
        jobs = Job.objects.filter(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        jobs = Job.objects.filter(session_key=session_key)
    
    # Apply filters
    if filter_form.is_valid():
        status = filter_form.cleaned_data.get('status')
        job_type = filter_form.cleaned_data.get('job_type')
        search = filter_form.cleaned_data.get('search')
        
        if status:
            jobs = jobs.filter(status=status)
        if job_type:
            jobs = jobs.filter(job_type=job_type)
        if search:
            jobs = jobs.filter(Q(name__icontains=search) | Q(description__icontains=search))
    
    # Pagination
    paginator = Paginator(jobs, 10)
    page_number = request.GET.get('page')
    jobs_page = paginator.get_page(page_number)
    
    # Calculate statistics
    if request.user.is_authenticated:
        user_jobs = Job.objects.filter(user=request.user)
    else:
        session_key = request.session.session_key or request.session.create()
        user_jobs = Job.objects.filter(session_key=session_key)
    
    stats = {
        'total_jobs': user_jobs.count(),
        'completed_jobs': user_jobs.filter(status='DONE').count(),
        'failed_jobs': user_jobs.filter(status='FAILED').count(),
        'pending_jobs': user_jobs.filter(status='PENDING').count(),
        'running_jobs': user_jobs.filter(status='RUNNING').count(),
    }
    
    # Job type breakdown
    job_type_stats = user_jobs.values('job_type').annotate(count=Count('id'))
    for stat in job_type_stats:
        stats[f"{stat['job_type'].lower()}_jobs"] = stat['count']
    
    # Check for anonymous jobs if user just logged in
    anonymous_jobs_count = 0
    if request.user.is_authenticated and request.session.session_key:
        anonymous_jobs_count = Job.objects.filter(
            session_key=request.session.session_key,
            user__isnull=True
        ).count()
    
    context = {
        'jobs': jobs_page,
        'filter_form': filter_form,
        'stats': stats,
        'anonymous_jobs_count': anonymous_jobs_count,
    }
    
    return render(request, 'jobs/dashboard.html', context)


def create_job(request):
    """
    View for creating new automation jobs.
    Handles both GET (show form) and POST (process form) requests.
    """
    if request.method == 'POST':
        form = JobCreationForm(request.POST, request.FILES)
        if form.is_valid():
            job = form.save(commit=False)
            
            # Set user or session key
            if request.user.is_authenticated:
                job.user = request.user
            else:
                if not request.session.session_key:
                    request.session.create()
                job.session_key = request.session.session_key
            
            job.save()
            
            # TODO: Start the appropriate Celery task based on job_type
            # This is where you'll integrate Celery task execution
            task_result = None
            
            if job.job_type == 'QUOTE':
                # task_result = execute_quote_job.delay(job.id)
                pass
            elif job.job_type == 'SCRAPER':
                # task_result = execute_scraper_job.delay(job.id)
                pass
            elif job.job_type == 'CSV':
                # task_result = execute_csv_job.delay(job.id)
                pass
            
            # Store task ID for tracking (when Celery is integrated)
            if task_result:
                job.result['task_id'] = task_result.id
                job.save()
            
            messages.success(request, f'Job "{job.name}" created successfully!')
            return redirect('jobs:dashboard')
    else:
        form = JobCreationForm()
    
    context = {
        'form': form,
        'title': 'Create New Job'
    }
    
    return render(request, 'jobs/create_job.html', context)


def job_detail(request, job_id):
    """
    View for displaying detailed information about a specific job.
    """
    # Get job based on user authentication status
    if request.user.is_authenticated:
        job = get_object_or_404(Job, id=job_id, user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            messages.error(request, 'Job not found.')
            return redirect('jobs:dashboard')
        job = get_object_or_404(Job, id=job_id, session_key=session_key)
    
    context = {
        'job': job,
    }
    
    return render(request, 'jobs/job_detail.html', context)


@require_http_methods(["POST"])
def delete_job(request, job_id):
    """
    View for deleting a job.
    """
    # Get job based on user authentication status
    if request.user.is_authenticated:
        job = get_object_or_404(Job, id=job_id, user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            messages.error(request, 'Job not found.')
            return redirect('jobs:dashboard')
        job = get_object_or_404(Job, id=job_id, session_key=session_key)
    
    job_name = job.name
    job.delete()
    
    messages.success(request, f'Job "{job_name}" deleted successfully!')
    return redirect('jobs:dashboard')


def job_status_api(request, job_id):
    """
    API endpoint to check job status (for AJAX polling).
    """
    try:
        # Get job based on user authentication status
        if request.user.is_authenticated:
            job = Job.objects.get(id=job_id, user=request.user)
        else:
            session_key = request.session.session_key
            if not session_key:
                return JsonResponse({'error': 'Session not found'}, status=404)
            job = Job.objects.get(id=job_id, session_key=session_key)
        
        return JsonResponse({
            'status': job.status,
            'updated_at': job.updated_at.isoformat(),
            'result': job.result
        })
    except Job.DoesNotExist:
        return JsonResponse({'error': 'Job not found'}, status=404)


@login_required
def migrate_anonymous_jobs(request):
    """
    View to migrate anonymous jobs to a logged-in user account.
    """
    if request.method == 'POST':
        form = AnonymousJobMigrationForm(request.POST)
        if form.is_valid() and form.cleaned_data.get('migrate_jobs'):
            session_key = request.session.session_key
            if session_key:
                # Migrate anonymous jobs to current user
                migrated_count = Job.objects.filter(
                    session_key=session_key,
                    user__isnull=True
                ).update(user=request.user, session_key=None)
                
                if migrated_count > 0:
                    messages.success(
                        request, 
                        f'Successfully migrated {migrated_count} anonymous jobs to your account!'
                    )
                else:
                    messages.info(request, 'No anonymous jobs found to migrate.')
            
        return redirect('jobs:dashboard')
    
    # For GET requests, redirect to dashboard
    return redirect('jobs:dashboard')


def stats_api(request):
    """
    API endpoint for dashboard statistics (for charts/widgets).
    """
    # Get jobs based on user authentication
    if request.user.is_authenticated:
        jobs = Job.objects.filter(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            return JsonResponse({'error': 'No session found'}, status=404)
        jobs = Job.objects.filter(session_key=session_key)
    
    # Calculate various statistics
    stats = {
        'total_jobs': jobs.count(),
        'status_breakdown': dict(jobs.values_list('status').annotate(Count('status')).values_list('status', 'status__count')),
        'type_breakdown': dict(jobs.values_list('job_type').annotate(Count('job_type')).values_list('job_type', 'job_type__count')),
        'recent_jobs': jobs.order_by('-created_at')[:5].values('id', 'name', 'status', 'created_at')
    }
    
    return JsonResponse(stats)


# TODO: Add views for bulk operations (delete multiple jobs, etc.)
# TODO: Add views for job templates/presets
# TODO: Add views for job scheduling (if using django-celery-beat)