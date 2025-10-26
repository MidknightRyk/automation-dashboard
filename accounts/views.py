from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse

from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm, UserUpdateForm
from jobs.models import Job


def register_view(request):
    """
    User registration view.
    """
    if request.user.is_authenticated:
        return redirect('jobs:dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            
            # Log the user in automatically
            login(request, user)
            
            # Check for anonymous jobs to migrate
            session_key = request.session.session_key
            if session_key:
                anonymous_jobs_count = Job.objects.filter(
                    session_key=session_key,
                    user__isnull=True
                ).count()
                
                if anonymous_jobs_count > 0:
                    messages.info(
                        request, 
                        f'You have {anonymous_jobs_count} anonymous jobs. '
                        'Would you like to migrate them to your account?'
                    )
            
            return redirect('jobs:dashboard')
    else:
        form = CustomUserCreationForm()
    
    context = {
        'form': form,
        'title': 'Create Account'
    }
    return render(request, 'accounts/register.html', context)


def login_view(request):
    """
    User login view.
    """
    if request.user.is_authenticated:
        return redirect('jobs:dashboard')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                
                # Check for anonymous jobs to migrate
                session_key = request.session.session_key
                if session_key:
                    anonymous_jobs_count = Job.objects.filter(
                        session_key=session_key,
                        user__isnull=True
                    ).count()
                    
                    if anonymous_jobs_count > 0:
                        messages.info(
                            request, 
                            f'You have {anonymous_jobs_count} anonymous jobs. '
                            'Would you like to migrate them to your account?'
                        )
                
                # Redirect to next page if specified
                next_page = request.GET.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect('jobs:dashboard')
    else:
        form = CustomAuthenticationForm()
    
    context = {
        'form': form,
        'title': 'Login'
    }
    return render(request, 'accounts/login.html', context)


def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('jobs:dashboard')


@login_required
def profile_view(request):
    """
    User profile view and edit.
    """
    user_profile, created = request.user.userprofile, False
    try:
        user_profile = request.user.userprofile
    except:
        from .models import UserProfile
        user_profile = UserProfile.objects.create(user=request.user)
        created = True
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, instance=user_profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=user_profile)
    
    # Get user's job statistics
    user_jobs = Job.objects.filter(user=request.user)
    job_stats = {
        'total': user_jobs.count(),
        'completed': user_jobs.filter(status='DONE').count(),
        'failed': user_jobs.filter(status='FAILED').count(),
        'pending': user_jobs.filter(status='PENDING').count(),
        'running': user_jobs.filter(status='RUNNING').count(),
    }
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'job_stats': job_stats,
        'title': 'Profile Settings'
    }
    return render(request, 'accounts/profile.html', context)