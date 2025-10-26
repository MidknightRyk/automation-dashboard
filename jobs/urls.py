from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    # Main dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Job management
    path('create/', views.create_job, name='create_job'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('job/<int:job_id>/delete/', views.delete_job, name='delete_job'),
    
    # API endpoints
    path('api/job/<int:job_id>/status/', views.job_status_api, name='job_status_api'),
    path('api/stats/', views.stats_api, name='stats_api'),
    
    # Anonymous job migration
    path('migrate-jobs/', views.migrate_anonymous_jobs, name='migrate_anonymous_jobs'),
]