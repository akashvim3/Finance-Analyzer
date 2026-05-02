"""
Admin configuration for news app.
"""
from django.contrib import admin
from apps.news.models import NewsArticle, UserNewsPreference


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    """News article admin interface."""
    list_display = ('title', 'source_name', 'published_at')
    list_filter = ('source_name', 'published_at')
    search_fields = ('title', 'description', 'source_name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(UserNewsPreference)
class UserNewsPreferenceAdmin(admin.ModelAdmin):
    """User news preference admin interface."""
    list_display = ('user', 'categories', 'daily_digest_enabled')
    list_filter = ('daily_digest_enabled', 'created_at')
    search_fields = ('user__email',)

