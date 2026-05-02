"""
Constants and enums used across the application.
"""
from django.db import models


class AssetType(models.TextChoices):
    """Asset type choices."""
    STOCK = 'stock', 'Stock'
    CRYPTO = 'crypto', 'Cryptocurrency'
    MUTUAL_FUND = 'mutual_fund', 'Mutual Fund'
    ETF = 'etf', 'Exchange Traded Fund'
    COMMODITY = 'commodity', 'Commodity'
    BOND = 'bond', 'Bond'
    FOREX = 'forex', 'Forex'


class TransactionType(models.TextChoices):
    """Transaction type choices."""
    BUY = 'buy', 'Buy'
    SELL = 'sell', 'Sell'
    DIVIDEND = 'dividend', 'Dividend'
    SPLIT = 'split', 'Stock Split'
    TRANSFER = 'transfer', 'Transfer'


class NotificationType(models.TextChoices):
    """Notification type choices."""
    PRICE_ALERT = 'price_alert', 'Price Alert'
    AI_INSIGHT = 'ai_insight', 'AI Insight'
    PORTFOLIO_UPDATE = 'portfolio_update', 'Portfolio Update'
    SYSTEM = 'system', 'System Notification'
    REPORT_READY = 'report_ready', 'Report Ready'


class AlertType(models.TextChoices):
    """Price alert type choices."""
    ABOVE = 'above', 'Price Above'
    BELOW = 'below', 'Price Below'
    CHANGE_PERCENT = 'change_percent', 'Price Change %'


class UserTier(models.TextChoices):
    """User subscription tier choices."""
    FREE = 'free', 'Free'
    PREMIUM = 'premium', 'Premium'
    PROFESSIONAL = 'professional', 'Professional'


class ReportType(models.TextChoices):
    """Report type choices."""
    PERFORMANCE = 'performance', 'Performance Report'
    HOLDING = 'holding', 'Holding Report'
    TAX = 'tax', 'Tax Report'
    ALLOCATION = 'allocation', 'Allocation Report'
    RISK = 'risk', 'Risk Analysis Report'


# API Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache TTL (in seconds)
CACHE_TTL_SHORT = 300  # 5 minutes
CACHE_TTL_MEDIUM = 1800  # 30 minutes
CACHE_TTL_LONG = 3600  # 1 hour

# Financial Constants
RISK_FREE_RATE = 0.02  # 2% annual risk-free rate
TRADING_DAYS_PER_YEAR = 252

