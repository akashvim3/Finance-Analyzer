"""
Pricing app - Real-time asset price history.
"""
from django.db import models
from apps.core.models import TimeStampedModel
from apps.core.constants import AssetType


class PriceHistory(TimeStampedModel):
    """
    Historical price data for assets.
    Fetched from Yahoo Finance and CoinGecko.
    """
    # Asset Reference
    symbol = models.CharField(max_length=50, db_index=True)
    asset_type = models.CharField(
        max_length=20,
        choices=AssetType.choices,
        default=AssetType.STOCK
    )
    
    # Price Data (OHLCV)
    open_price = models.DecimalField(max_digits=18, decimal_places=8, null=True, blank=True)
    high_price = models.DecimalField(max_digits=18, decimal_places=8, null=True, blank=True)
    low_price = models.DecimalField(max_digits=18, decimal_places=8, null=True, blank=True)
    close_price = models.DecimalField(max_digits=18, decimal_places=8, null=True, blank=True)
    price = models.DecimalField(max_digits=18, decimal_places=8)  # Current/closing price
    volume = models.BigIntegerField(null=True, blank=True)
    
    # Timestamp
    date = models.DateField(db_index=True)
    time_fetched = models.DateTimeField(auto_now_add=True)
    
    # Metadata
    source = models.CharField(
        max_length=50,
        choices=[
            ('yahoo_finance', 'Yahoo Finance'),
            ('coingecko', 'CoinGecko'),
            ('manual', 'Manual Entry'),
        ],
        default='yahoo_finance'
    )
    
    class Meta:
        db_table = 'pricing_pricehistory'
        ordering = ['-date']
        unique_together = ('symbol', 'date')
        indexes = [
            models.Index(fields=['symbol']),
            models.Index(fields=['date']),
            models.Index(fields=['symbol', '-date']),
        ]

    def __str__(self):
        return f"{self.symbol} - {self.date} @ ${self.price}"

