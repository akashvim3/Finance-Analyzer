"""
Admin configuration for notifications app.
"""
from django.contrib import admin
from apps.notifications.models import Notification, PriceAlert


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Notification admin interface."""
    list_display = (
        'user', 'notification_type', 'title',
        'is_read', 'created_at'
    )
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__email', 'title', 'message')
    readonly_fields = ('created_at', 'updated_at')
    actions = ['mark_as_read', 'mark_as_unread']

    def mark_as_read(self, request, queryset):
        """Mark notifications as read."""
        queryset.update(is_read=True)

    def mark_as_unread(self, request, queryset):
        """Mark notifications as unread."""
        queryset.update(is_read=False)


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    """Price alert admin interface."""
    list_display = (
        'user', 'symbol', 'alert_type',
        'threshold_value', 'is_active', 'created_at'
    )
    list_filter = ('alert_type', 'is_active', 'created_at')
    search_fields = ('user__email', 'symbol')
    readonly_fields = ('created_at', 'updated_at')

