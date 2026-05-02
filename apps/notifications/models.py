"""
Notifications app - Alerts and notifications system.
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel
from apps.core.constants import NotificationType, AlertType

User = get_user_model()


class Notification(TimeStampedModel):
    """
    User notification (price alerts, AI insights, system notifications).
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    
    # Notification Content
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    
    # Data Reference
    asset_id = models.IntegerField(null=True, blank=True)  # Reference to Asset
    related_data = models.JSONField(default=dict, blank=True)
    
    # Status
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'notifications_notification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['is_read']),
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.user.email}"

    def mark_as_read(self):
        """Mark notification as read."""
        from django.utils import timezone
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()


class PriceAlert(TimeStampedModel):
    """
    Price alert for asset price monitoring.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='price_alerts'
    )
    
    # Asset Reference
    symbol = models.CharField(max_length=50, db_index=True)
    asset_id = models.IntegerField(null=True, blank=True)
    
    # Alert Parameters
    alert_type = models.CharField(
        max_length=20,
        choices=AlertType.choices
    )
    threshold_value = models.DecimalField(max_digits=18, decimal_places=8)
    
    # Status
    is_active = models.BooleanField(default=True, db_index=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    triggered_count = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'notifications_pricealert'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['is_active']),
            models.Index(fields=['symbol']),
        ]

    def __str__(self):
        return f"Alert {self.get_alert_type_display()} ${self.threshold_value} for {self.symbol}"

