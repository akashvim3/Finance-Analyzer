"""
ViewSets for chatbot app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import OrderingFilter

from apps.chatbot.models import ChatSession, ChatLog
from apps.chatbot.serializers import (
    ChatSessionSerializer, ChatSessionDetailSerializer,
    ChatLogSerializer, ChatMessageSerializer
)
from apps.chatbot.services import ChatbotService


class ChatSessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for chat sessions.
    CRUD operations for chat sessions.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ChatSessionSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return only current user's chat sessions."""
        return ChatSession.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        """Use detail serializer for retrieve."""
        if self.action == 'retrieve':
            return ChatSessionDetailSerializer
        return ChatSessionSerializer

    def create(self, request, *args, **kwargs):
        """Create new chat session."""
        title = request.data.get('title', f"Chat - {request.user.email}")
        session = ChatbotService.create_session(request.user, title)
        serializer = ChatSessionSerializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """Send message and get AI response."""
        session = self.get_object()
        serializer = ChatMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        message_content = serializer.validated_data['content']
        response_text, structured_data = ChatbotService.process_user_message(
            session, message_content
        )

        # Get updated chat history
        messages = ChatLog.objects.filter(session=session).order_by('created_at')
        messages_serializer = ChatLogSerializer(messages, many=True)

        return Response({
            'user_message': message_content,
            'ai_response': response_text,
            'structured_data': structured_data,
            'history': messages_serializer.data
        })

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Get chat history for session."""
        session = self.get_object()
        messages = ChatbotService.get_session_history(session)
        serializer = ChatLogSerializer(messages, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent chat sessions."""
        sessions = ChatSession.objects.filter(
            user=request.user, is_active=True
        ).order_by('-updated_at')[:5]
        serializer = ChatSessionSerializer(sessions, many=True)
        return Response(serializer.data)

