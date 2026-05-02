"""
Admin configuration for reports app.
"""
from django.contrib import admin
from apps.reports.models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """Report admin interface."""
    list_display = (
        'user', 'report_type', 'start_date', 'end_date',
        'status', 'created_at'
    )
    list_filter = ('report_type', 'start_date', 'end_date', 'status', 'created_at')
    search_fields = ('user__email', 'report_type')
    readonly_fields = ('created_at', 'updated_at', 'generated_at')

