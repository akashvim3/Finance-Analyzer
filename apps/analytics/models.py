"""
Analytics app - Portfolio metrics and performance calculations.
"""
from django.db import models
from django.contrib.postgres.fields import ArrayField
from apps.core.models import TimeStampedModel
from apps.portfolio.models import Portfolio


class AnalyticsCache(TimeStampedModel):
    """
    Cached analytics metrics for portfolio.
    Updated hourly by Celery task to avoid expensive calculations.
    """
    portfolio = models.OneToOneField(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='analytics_cache'
    )
    
    # Performance Metrics
    total_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    total_return_amount = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    ytd_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    three_month_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    one_year_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    cagr = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text="Compound Annual Growth Rate"
    )
    
    # Risk Metrics
    volatility = models.DecimalField(
        max_digits=6, decimal_places=4, null=True, blank=True,
        help_text="Standard deviation of returns"
    )
    sharpe_ratio = models.DecimalField(
        max_digits=6, decimal_places=4, null=True, blank=True,
        help_text="Risk-adjusted return metric"
    )
    max_drawdown = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text="Largest peak-to-trough decline"
    )
    best_day = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    worst_day = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    
    # Correlation Matrix (JSON)
    correlation_matrix = models.JSONField(default=dict, blank=True)
    
    # Cache Info
    cache_ttl = models.IntegerField(default=3600, help_text="Cache time-to-live in seconds")
    
    class Meta:
        db_table = 'analytics_analyticscache'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['portfolio']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"Analytics for {self.portfolio.user.email}"

