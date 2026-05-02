"""
News Service - Financial news fetching and filtering.
"""
import requests
from datetime import datetime, timedelta
from django.core.cache import cache
from apps.news.models import NewsArticle, UserNewsPreference
from apps.portfolio.models import Asset
from apps.core.constants import CACHE_TTL_MEDIUM
from apps.core.exceptions import ExternalAPIError
import os


class NewsService:
    """
    Service for fetching and managing financial news.
    """

    def __init__(self):
        self.newsapi_key = os.getenv('NEWSAPI_API_KEY', '')
        self.newsapi_url = 'https://newsapi.org/v2/everything'

    def fetch_latest_news(self, query='finance', days=1):
        """
        Fetch latest news from NewsAPI.
        Called by Celery task every 30 minutes.
        """
        if not self.newsapi_key:
            raise ExternalAPIError("NewsAPI key not configured")

        cache_key = f"news:latest:{query}"
        cached_news = cache.get(cache_key)

        if cached_news:
            return cached_news

        try:
            from_date = (datetime.now() - timedelta(days=days)).isoformat()

            params = {
                'q': query,
                'from': from_date,
                'sortBy': 'publishedAt',
                'language': 'en',
                'apiKey': self.newsapi_key,
            }

            response = requests.get(self.newsapi_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data['status'] != 'ok':
                raise ExternalAPIError(data.get('message', 'NewsAPI error'))

            articles = []
            for article in data.get('articles', []):
                # Skip if article already exists
                if NewsArticle.objects.filter(url=article['url']).exists():
                    continue

                news_obj = NewsArticle.objects.create(
                    title=article['title'],
                    description=article.get('description', ''),
                    content=article.get('content', ''),
                    url=article['url'],
                    image_url=article.get('urlToImage', ''),
                    source_name=article['source']['name'],
                    author=article.get('author', ''),
                    published_at=datetime.fromisoformat(
                        article['publishedAt'].replace('Z', '+00:00')
                    ),
                )

                # Extract relevant symbols
                relevant_symbols = NewsService.extract_symbols(article)
                news_obj.relevant_symbols = relevant_symbols
                news_obj.save()

                articles.append(news_obj)

            cache.set(cache_key, articles, CACHE_TTL_MEDIUM)
            return articles

        except requests.exceptions.RequestException as e:
            raise ExternalAPIError(f"Error fetching news: {str(e)}")

    @staticmethod
    def extract_symbols(article):
        """
        Extract stock/crypto symbols from article.
        """
        symbols_dict = {}
        text = (article['title'] + ' ' + article.get('description', '')).upper()

        # Common symbols to search for
        common_symbols = {
            'AAPL': 0.95,
            'MSFT': 0.90,
            'GOOG': 0.90,
            'AMZN': 0.85,
            'TSLA': 0.95,
            'META': 0.90,
            'NVDA': 0.85,
            'BTC': 0.90,
            'ETH': 0.85,
            'SPY': 0.80,
            'QQQ': 0.75,
        }

        for symbol in common_symbols.keys():
            if symbol in text:
                symbols_dict[symbol] = common_symbols[symbol]

        return symbols_dict

    @staticmethod
    def get_portfolio_news(user, limit=10):
        """
        Get news relevant to user's portfolio.
        """
        # Get user's portfolio symbols
        portfolio = user.portfolio
        user_symbols = Asset.objects.filter(
            portfolio=portfolio
        ).values_list('symbol', flat=True).distinct()

        if not user_symbols:
            return []

        # Get news articles mentioning user's assets
        news_articles = NewsArticle.objects.filter(
            relevant_symbols__has_any=list(user_symbols)
        ).order_by('-published_at')[:limit]

        # Calculate relevance score
        articles_with_score = []
        for article in news_articles:
            score = 0
            for symbol in user_symbols:
                score += article.relevant_symbols.get(symbol, 0)

            articles_with_score.append({
                'article': article,
                'relevance_score': min(score, 1.0)
            })

        return sorted(
            articles_with_score,
            key=lambda x: x['relevance_score'],
            reverse=True
        )

    @staticmethod
    def filter_by_category(category, limit=10):
        """
        Get news filtered by category.
        """
        category_queries = {
            'tech': 'technology OR AAPL OR MSFT OR GOOG',
            'crypto': 'bitcoin OR ethereum OR cryptocurrency',
            'markets': 'stock market OR economy OR Fed',
            'finance': 'finance OR investment OR banking',
        }

        query = category_queries.get(category, category)
        service = NewsService()

        try:
            return service.fetch_latest_news(query=query)[:limit]
        except:
            # Fallback to database
            return NewsArticle.objects.order_by('-published_at')[:limit]

    @staticmethod
    def get_trending_topics():
        """
        Get trending topics from recent news.
        """
        recent_news = NewsArticle.objects.filter(
            published_at__gte=datetime.now() - timedelta(days=7)
        ).order_by('-published_at')[:100]

        topic_score = {}
        for article in recent_news:
            for symbol, score in article.relevant_symbols.items():
                topic_score[symbol] = topic_score.get(symbol, 0) + score

        trending = sorted(
            topic_score.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]

        return trending

    @staticmethod
    def set_user_preferences(user, categories, sources):
        """
        Set user news preferences.
        """
        preference, created = UserNewsPreference.objects.get_or_create(user=user)
        preference.categories = categories
        preference.preferred_sources = sources
        preference.save()
        return preference

    @staticmethod
    def get_user_preferences(user):
        """
        Get user news preferences.
        """
        return UserNewsPreference.objects.get_or_create(user=user)[0]

    @staticmethod
    def search_news(query, limit=20):
        """
        Search news articles.
        """
        return NewsArticle.objects.filter(
            title__icontains=query
        ) | NewsArticle.objects.filter(
            description__icontains=query
        ) | NewsArticle.objects.filter(
            content__icontains=query
        ).order_by('-published_at')[:limit]

