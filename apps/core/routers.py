"""
API Router configuration.
"""
from rest_framework.routers import DefaultRouter
from apps.accounts.views import CustomUserViewSet
from apps.portfolio.views import PortfolioViewSet, AssetViewSet, TransactionViewSet
from apps.analytics.views import AnalyticsViewSet
from apps.chatbot.views import ChatSessionViewSet, ChatLogViewSet
from apps.notifications.views import NotificationViewSet
from apps.news.views import NewsArticleViewSet
from apps.reports.views import ReportViewSet

# Initialize router
router = DefaultRouter()

# Register viewsets
router.register(r'users', CustomUserViewSet, basename='user')
router.register(r'portfolio', PortfolioViewSet, basename='portfolio')
router.register(r'assets', AssetViewSet, basename='asset')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'analytics', AnalyticsViewSet, basename='analytics')
router.register(r'chatbot/sessions', ChatSessionViewSet, basename='chat-session')
router.register(r'chatbot/logs', ChatLogViewSet, basename='chat-log')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'news', NewsArticleViewSet, basename='news')
router.register(r'reports', ReportViewSet, basename='report')

# Get URL patterns
urlpatterns = router.urls

