"""
Chatbot app - AI chat system.
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel

User = get_user_model()


class ChatSession(TimeStampedModel):
    """
    Chat session between user and AI assistant.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_sessions'
    )
    title = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'chatbot_chatsession'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"Chat - {self.user.email} ({self.created_at.strftime('%Y-%m-%d')})"


class ChatLog(TimeStampedModel):
    """
    Individual chat message in a session.
    """
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_messages'
    )
    
    # Message Info
    MESSAGE_TYPE_CHOICES = [
        ('user', 'User Message'),
        ('ai', 'AI Response'),
    ]
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPE_CHOICES)
    content = models.TextField()
    
    # Structured Data (for AI responses with data)
    structured_data = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'chatbot_chatlog'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['session']),
            models.Index(fields=['user']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.message_type.upper()}: {self.content[:50]}..."

