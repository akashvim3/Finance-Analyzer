"""
News app - Financial news articles and feed.
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel

User = get_user_model()


class NewsArticle(TimeStampedModel):
    """
    Financial news article with portfolio relevance.
    """
    # Article Content
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    content = models.TextField(blank=True)
    url = models.URLField(max_length=2000, unique=True)
    image_url = models.URLField(max_length=2000, blank=True, null=True)
    
    # Source & Attribution
    source_name = models.CharField(max_length=255)
    source_url = models.URLField(max_length=2000, blank=True)
    author = models.CharField(max_length=255, blank=True)
    
    # Relevance
    relevant_symbols = models.JSONField(
        default=dict, blank=True,
        help_text="{'AAPL': 0.95, 'MSFT': 0.85}"
    )
    relevant_categories = models.JSONField(
        default=list, blank=True,
        help_text="['tech', 'markets', 'finance']"
    )
    
    # Timestamps
    published_at = models.DateTimeField(db_index=True)
    fetched_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'news_newsarticle'
        ordering = ['-published_at']
        indexes = [
            models.Index(fields=['-published_at']),
            models.Index(fields=['source_name']),
        ]

    def __str__(self):
        return f"{self.title[:60]}... - {self.source_name}"


class UserNewsPreference(TimeStampedModel):
    """
    User preferences for news feed.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='news_preference'
    )
    
    # Preferences
    categories = models.JSONField(
        default=list, blank=True,
        help_text="['tech', 'finance', 'markets']"
    )
    preferred_sources = models.JSONField(
        default=list, blank=True,
        help_text="['reuters', 'bloomberg']"
    )
    
    # Settings
    daily_digest_enabled = models.BooleanField(default=True)
    digest_time = models.TimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'news_usernewspreference'
        ordering = ['-created_at']

    def __str__(self):
        return f"News preferences for {self.user.email}"

