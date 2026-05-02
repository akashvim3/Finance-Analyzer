"""
ViewSets for news app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.news.models import NewsArticle, UserNewsPreference
from apps.news.serializers import NewsArticleSerializer, UserNewsPreferenceSerializer
from apps.news.services import NewsService


class NewsArticleViewSet(
    viewsets.mixins.ListModelMixin,
    viewsets.mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    """
    ViewSet for news articles.
    List and retrieve news articles.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = NewsArticleSerializer
    queryset = NewsArticle.objects.all().order_by('-published_at')
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['title', 'description', 'source_name']
    ordering_fields = ['published_at']
    ordering = ['-published_at']

    @action(detail=False, methods=['get'])
    def portfolio(self, request):
        """Get news relevant to user's portfolio."""
        articles = NewsService.get_portfolio_news(request.user, limit=20)
        
        # Convert to dict format for serialization
        articles_data = [item['article'] for item in articles]
        serializer = NewsArticleSerializer(articles_data, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending topics."""
        trending = NewsService.get_trending_topics()
        return Response({'trending': trending})

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search news articles."""
        query = request.query_params.get('q', '')
        if not query:
            return Response(
                {'error': 'Search query required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        articles = NewsService.search_news(query, limit=20)
        serializer = NewsArticleSerializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def category(self, request):
        """Get news by category."""
        category = request.query_params.get('category', 'finance')
        articles = NewsService.filter_by_category(category, limit=20)
        serializer = NewsArticleSerializer(articles, many=True)
        return Response(serializer.data)


class UserNewsPreferenceViewSet(viewsets.ViewSet):
    """
    ViewSet for news preferences.
    Manage user news preferences.
    """
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def my_preferences(self, request):
        """Get current user's preferences."""
        preference = NewsService.get_user_preferences(request.user)
        serializer = UserNewsPreferenceSerializer(preference)
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def update_preferences(self, request):
        """Update user preferences."""
        preference = NewsService.get_user_preferences(request.user)
        serializer = UserNewsPreferenceSerializer(
            preference, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

