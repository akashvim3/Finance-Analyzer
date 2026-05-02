"""
Portfolio app - Portfolio management, assets, and transactions.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, DecimalValidator
from decimal import Decimal
from apps.core.models import TimeStampedModel
from apps.core.constants import AssetType, TransactionType

User = get_user_model()


class Portfolio(TimeStampedModel):
    """
    User's investment portfolio.
    Contains all assets, transactions, and cached metrics.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='portfolio'
    )
    name = models.CharField(max_length=255, default='My Portfolio')
    description = models.TextField(blank=True, null=True)
    
    # Cached Metrics (Updated by Celery tasks)
    total_value = models.DecimalField(
        max_digits=20, decimal_places=2, default=0,
        validators=[MinValueValidator(Decimal('0'))]
    )
    total_invested = models.DecimalField(
        max_digits=20, decimal_places=2, default=0,
        validators=[MinValueValidator(Decimal('0'))]
    )
    total_profit_loss = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    total_profit_loss_percent = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Performance Metrics (Cached)
    ytd_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    three_month_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    one_year_return = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    
    # Risk Metrics (Cached)
    volatility = models.DecimalField(max_digits=6, decimal_places=4, null=True, blank=True)
    sharpe_ratio = models.DecimalField(max_digits=6, decimal_places=4, null=True, blank=True)
    max_drawdown = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    
    # Metadata
    is_public = models.BooleanField(default=False)
    last_calculated_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'portfolio_portfolio'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.user.email}'s Portfolio - ${self.total_value:.2f}"

    def recalculate_metrics(self):
        """
        Recalculate all portfolio metrics.
        Called by signal or Celery task.
        """
        from apps.analytics.services import AnalyticsService
        AnalyticsService().recalculate_portfolio_metrics(self)


class Asset(TimeStampedModel):
    """
    Individual investment asset/holding.
    Represents a stock, crypto, mutual fund, etc.
    """
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='assets'
    )
    
    # Asset Information
    symbol = models.CharField(max_length=50)  # AAPL, BTC, MSFT, etc
    asset_type = models.CharField(
        max_length=20,
        choices=AssetType.choices,
        default=AssetType.STOCK
    )
    name = models.CharField(max_length=255, blank=True)  # Full name
    
    # Holding Information
    quantity = models.DecimalField(
        max_digits=18, decimal_places=8,  # Support fractions & crypto
        validators=[MinValueValidator(Decimal('0.00000001'))]
    )
    buy_price = models.DecimalField(
        max_digits=18, decimal_places=8,
        validators=[MinValueValidator(Decimal('0.00000001'))]
    )
    buy_date = models.DateField()
    
    # Current Values (Cached, updated every 5 min)
    current_price = models.DecimalField(
        max_digits=18, decimal_places=8, null=True, blank=True
    )
    current_value = models.DecimalField(
        max_digits=20, decimal_places=2, default=0
    )
    cost_basis = models.DecimalField(
        max_digits=20, decimal_places=2,
        help_text="Total amount invested"
    )
    profit_loss = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    profit_loss_percent = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Allocation
    allocation_percent = models.DecimalField(
        max_digits=6, decimal_places=2, default=0,
        help_text="Percentage of total portfolio"
    )
    
    class Meta:
        db_table = 'portfolio_asset'
        ordering = ['-created_at']
        unique_together = ('portfolio', 'symbol')
        indexes = [
            models.Index(fields=['portfolio']),
            models.Index(fields=['symbol']),
            models.Index(fields=['asset_type']),
        ]

    def __str__(self):
        return f"{self.symbol} ({self.quantity}) - ${self.current_value:.2f}"

    def save(self, *args, **kwargs):
        """Calculate cost basis and P&L before saving."""
        self.cost_basis = self.quantity * self.buy_price
        if self.current_price:
            self.current_value = self.quantity * self.current_price
            self.profit_loss = self.current_value - self.cost_basis
            if self.cost_basis != 0:
                self.profit_loss_percent = (self.profit_loss / self.cost_basis) * 100
        super().save(*args, **kwargs)


class Transaction(TimeStampedModel):
    """
    Individual buy/sell transaction.
    Tracks all transaction history for an asset.
    """
    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    
    # Transaction Details
    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices
    )
    quantity = models.DecimalField(
        max_digits=18, decimal_places=8,
        validators=[MinValueValidator(Decimal('0.00000001'))]
    )
    price = models.DecimalField(
        max_digits=18, decimal_places=8,
        help_text="Price per unit at time of transaction",
        validators=[MinValueValidator(Decimal('0'))]
    )
    total_amount = models.DecimalField(
        max_digits=20, decimal_places=2,
        help_text="quantity * price"
    )
    
    # Transaction Info
    transaction_date = models.DateField()
    fees = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text="Transaction fees/commissions"
    )
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'portfolio_transaction'
        ordering = ['-transaction_date', '-created_at']
        indexes = [
            models.Index(fields=['asset']),
            models.Index(fields=['portfolio']),
            models.Index(fields=['transaction_type']),
            models.Index(fields=['-transaction_date']),
        ]

    def __str__(self):
        return f"{self.transaction_type.upper()} {self.quantity} {self.asset.symbol} @ ${self.price}"

    def save(self, *args, **kwargs):
        """Calculate total amount before saving."""
        self.total_amount = self.quantity * self.price
        super().save(*args, **kwargs)

