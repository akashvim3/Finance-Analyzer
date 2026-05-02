"""
Signal handlers for Portfolio Analyzer SaaS.
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from apps.portfolio.models import Portfolio
from apps.notifications.models import Notification

User = get_user_model()


@receiver(post_save, sender=User)
def create_user_portfolio(sender, instance, created, **kwargs):
    """Create portfolio when new user is created."""
    if created:
        Portfolio.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def create_welcome_notification(sender, instance, created, **kwargs):
    """Send welcome notification to new user."""
    if created:
        Notification.objects.create(
            user=instance,
            notification_type='system',
            title='Welcome to Glacier Finance',
            message='Welcome! Get started by adding your first investment.',
            data={'action': 'go_to_portfolio'}
        )

