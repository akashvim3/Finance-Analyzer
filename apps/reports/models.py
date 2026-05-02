"""
Reports app - Portfolio reports and exports.
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel
from apps.portfolio.models import Portfolio
from apps.core.constants import ReportType

User = get_user_model()


class Report(TimeStampedModel):
    """
    Generated portfolio report (PDF, CSV, etc).
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reports'
    )
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='reports'
    )
    
    # Report Info
    report_type = models.CharField(
        max_length=50,
        choices=ReportType.choices
    )
    title = models.CharField(max_length=255)
    
    # Report Parameters
    start_date = models.DateField()
    end_date = models.DateField()
    include_assets = models.JSONField(
        default=list, blank=True,
        help_text="Array of asset IDs to include"
    )
    
    # Files
    pdf_file = models.FileField(upload_to='reports/pdf/', null=True, blank=True)
    csv_file = models.FileField(upload_to='reports/csv/', null=True, blank=True)
    
    # Report Data (complete report as JSON)
    json_data = models.JSONField(default=dict, blank=True)
    
    # Status
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    
    # Metadata
    generated_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'reports_report'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['portfolio']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.get_report_type_display()} - {self.user.email}"

