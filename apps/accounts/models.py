"""
Accounts app - User authentication and management.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.core.models import TimeStampedModel
from apps.core.constants import UserTier


class CustomUser(AbstractUser, TimeStampedModel):
    """
    Custom user model extending Django's AbstractUser.
    Adds profile fields, subscription info, and preferences.
    """
    # Contact & Profile
    phone = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    # Account Status
    email_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Subscription & Tier
    tier = models.CharField(
        max_length=20,
        choices=UserTier.choices,
        default=UserTier.FREE
    )
    subscription_start_date = models.DateTimeField(null=True, blank=True)
    subscription_end_date = models.DateTimeField(null=True, blank=True)
    
    # Preferences
    currency = models.CharField(max_length=3, default='USD')  # USD, EUR, INR, etc
    time_format = models.CharField(
        max_length=10,
        choices=[('12h', '12-Hour'), ('24h', '24-Hour')],
        default='24h'
    )
    theme = models.CharField(
        max_length=10,
        choices=[('dark', 'Dark'), ('light', 'Light')],
        default='dark'
    )
    timezone = models.CharField(max_length=50, default='UTC')
    
    # Notification Settings
    notifications_enabled = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    
    # Metadata
    last_login = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        db_table = 'accounts_customuser'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
            models.Index(fields=['is_active']),
            models.Index(fields=['tier']),
        ]

    def __str__(self):
        return f"{self.email} ({self.get_tier_display()})"

    def is_premium(self):
        """Check if user has premium or higher tier."""
        return self.tier in [UserTier.PREMIUM, UserTier.PROFESSIONAL]

    def is_professional(self):
        """Check if user has professional tier."""
        return self.tier == UserTier.PROFESSIONAL

