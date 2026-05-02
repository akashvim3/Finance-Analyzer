"""
Admin configuration for chatbot app.
"""
from django.contrib import admin
from apps.chatbot.models import ChatSession, ChatLog


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """Chat session admin interface."""
    list_display = ('user', 'title', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__email', 'title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ChatLog)
class ChatLogAdmin(admin.ModelAdmin):
    """Chat log admin interface."""
    list_display = ('session', 'user', 'message_type', 'created_at')
    list_filter = ('message_type', 'created_at')
    search_fields = ('session__user__email', 'content')
    readonly_fields = ('created_at', 'updated_at')

