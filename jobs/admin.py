from django.contrib import admin
from .models import Job, JobStats


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """
    Admin interface for Job model.
    """
    list_display = ['name', 'job_type', 'status', 'user', 'created_at', 'updated_at']
    list_filter = ['job_type', 'status', 'created_at']
    search_fields = ['name', 'description', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'job_type', 'description', 'user', 'session_key')
        }),
        ('Status & Results', {
            'fields': ('status', 'result', 'file_upload')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(JobStats)
class JobStatsAdmin(admin.ModelAdmin):
    """
    Admin interface for JobStats model.
    """
    list_display = ['date', 'total_jobs', 'completed_jobs', 'failed_jobs']
    list_filter = ['date']
    readonly_fields = ['date']