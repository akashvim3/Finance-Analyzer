"""
Serializers for news app.
"""
from rest_framework import serializers
from apps.news.models import NewsArticle, UserNewsPreference


class NewsArticleSerializer(serializers.ModelSerializer):
    """Serializer for NewsArticle."""
    
    class Meta:
        model = NewsArticle
        fields = (
            'id', 'title', 'description', 'content', 'url', 'image_url',
            'source_name', 'author', 'relevant_symbols', 'relevant_categories',
            'published_at', 'fetched_at'
        )
        read_only_fields = fields


class UserNewsPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for UserNewsPreference."""
    
    class Meta:
        model = UserNewsPreference
        fields = (
            'id', 'user', 'categories', 'preferred_sources',
            'daily_digest_enabled', 'digest_time', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')

