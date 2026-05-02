"""
Celery tasks for Portfolio Analyzer SaaS.
"""
from celery import shared_task
from django.contrib.auth import get_user_model
from apps.portfolio.models import Portfolio, Asset, PriceHistory
from apps.notifications.services import NotificationService
from apps.analytics.services import AnalyticsService
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


@shared_task
def update_asset_prices():
    """
    Periodically update asset prices from external APIs.
    Run every hour.
    """
    try:
        from apps.pricing.services import PriceService
        PriceService.update_all_prices()
        logger.info("Asset prices updated successfully")
    except Exception as e:
        logger.error(f"Error updating asset prices: {str(e)}")


@shared_task
def check_price_alerts():
    """
    Check price alerts and notify users.
    Run every 30 minutes.
    """
    try:
        NotificationService.check_and_send_price_alerts()
        logger.info("Price alerts checked")
    except Exception as e:
        logger.error(f"Error checking price alerts: {str(e)}")


@shared_task
def update_portfolio_metrics():
    """
    Update portfolio metrics for all users.
    Run daily.
    """
    try:
        for portfolio in Portfolio.objects.all():
            AnalyticsService.update_portfolio_metrics(portfolio)
        logger.info("Portfolio metrics updated")
    except Exception as e:
        logger.error(f"Error updating portfolio metrics: {str(e)}")


@shared_task
def fetch_market_news():
    """
    Fetch latest market news.
    Run every 4 hours.
    """
    try:
        from apps.news.services import NewsService
        NewsService.fetch_and_store_news()
        logger.info("Market news fetched")
    except Exception as e:
        logger.error(f"Error fetching news: {str(e)}")


@shared_task
def generate_daily_digest(user_id):
    """
    Generate and send daily digest to user.
    """
    try:
        user = User.objects.get(id=user_id)
        NotificationService.send_daily_digest(user)
        logger.info(f"Daily digest sent to {user.email}")
    except Exception as e:
        logger.error(f"Error generating digest: {str(e)}")


@shared_task
def cleanup_old_data():
    """
    Cleanup old data (price history, old notifications).
    Run weekly.
    """
    try:
        from datetime import timedelta
        from django.utils import timezone
        
        # Delete price history older than 1 year
        cutoff_date = timezone.now() - timedelta(days=365)
        PriceHistory.objects.filter(date__lt=cutoff_date).delete()
        
        logger.info("Old data cleaned up")
    except Exception as e:
        logger.error(f"Error cleaning up data: {str(e)}")

