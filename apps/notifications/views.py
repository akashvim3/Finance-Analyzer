"""
ViewSets for notifications app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import OrderingFilter

from apps.notifications.models import Notification, PriceAlert
from apps.notifications.serializers import (
    NotificationSerializer, PriceAlertSerializer, CreatePriceAlertSerializer
)
from apps.notifications.services import NotificationService


class NotificationViewSet(
    viewsets.mixins.ListModelMixin,
    viewsets.mixins.RetrieveModelMixin,
    viewsets.mixins.DestroyModelMixin,
    viewsets.GenericViewSet
):
    """
    ViewSet for notifications.
    List, retrieve, and delete notifications.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ['created_at', 'is_read']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return only current user's notifications."""
        return Notification.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get all unread notifications."""
        notifications = NotificationService.get_unread_notifications(request.user)
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read."""
        NotificationService.mark_all_read(request.user)
        return Response({'detail': 'All notifications marked as read.'})

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark single notification as read."""
        notification = self.get_object()
        NotificationService.mark_notification_read(notification)
        serializer = NotificationSerializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def count_unread(self, request):
        """Get count of unread notifications."""
        count = Notification.objects.filter(
            user=request.user, is_read=False
        ).count()
        return Response({'unread_count': count})


class PriceAlertViewSet(viewsets.ModelViewSet):
    """
    ViewSet for price alerts.
    CRUD operations for price alerts.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = PriceAlertSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ['created_at', 'threshold_value']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return only current user's alerts."""
        return PriceAlert.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        """Create new price alert."""
        serializer = CreatePriceAlertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        alert = NotificationService.create_price_alert(
            user=request.user,
            symbol=serializer.validated_data['symbol'],
            alert_type=serializer.validated_data['alert_type'],
            threshold_value=serializer.validated_data['threshold_value']
        )

        output_serializer = PriceAlertSerializer(alert)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate an alert."""
        alert = self.get_object()
        NotificationService.deactivate_alert(alert)
        serializer = PriceAlertSerializer(alert)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get all active alerts."""
        alerts = PriceAlert.objects.filter(user=request.user, is_active=True)
        serializer = PriceAlertSerializer(alerts, many=True)
        return Response(serializer.data)

