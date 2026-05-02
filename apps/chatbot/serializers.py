"""
Serializers for chatbot app.
"""
from rest_framework import serializers
from apps.chatbot.models import ChatSession, ChatLog


class ChatLogSerializer(serializers.ModelSerializer):
    """Serializer for ChatLog."""
    
    class Meta:
        model = ChatLog
        fields = (
            'id', 'session', 'message_type', 'content',
            'structured_data', 'created_at'
        )
        read_only_fields = ('id', 'created_at')


class ChatSessionSerializer(serializers.ModelSerializer):
    """Serializer for ChatSession."""
    message_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatSession
        fields = ('id', 'user', 'title', 'is_active', 'message_count', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')

    def get_message_count(self, obj):
        """Get count of messages in session."""
        return obj.messages.count()


class ChatSessionDetailSerializer(ChatSessionSerializer):
    """Detailed chat session with messages."""
    messages = ChatLogSerializer(many=True, read_only=True)
    
    class Meta(ChatSessionSerializer.Meta):
        fields = ChatSessionSerializer.Meta.fields + ('messages',)


class ChatMessageSerializer(serializers.Serializer):
    """Serializer for sending chat messages."""
    content = serializers.CharField(max_length=5000)
    
    def validate_content(self, value):
        if len(value.strip()) == 0:
            raise serializers.ValidationError("Message cannot be empty.")
        return value

