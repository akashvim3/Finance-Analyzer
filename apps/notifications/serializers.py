"""
Serializers for notifications app.
"""
from rest_framework import serializers
from apps.notifications.models import Notification, PriceAlert
from apps.core.constants import NotificationType, AlertType


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""
    notification_type_display = serializers.CharField(
        source='get_notification_type_display', read_only=True
    )
    
    class Meta:
        model = Notification
        fields = (
            'id', 'user', 'notification_type', 'notification_type_display',
            'title', 'message', 'asset_id', 'related_data', 'is_read',
            'read_at', 'created_at'
        )
        read_only_fields = ('id', 'user', 'read_at', 'created_at')


class PriceAlertSerializer(serializers.ModelSerializer):
    """Serializer for PriceAlert model."""
    alert_type_display = serializers.CharField(
        source='get_alert_type_display', read_only=True
    )
    
    class Meta:
        model = PriceAlert
        fields = (
            'id', 'user', 'symbol', 'asset_id', 'alert_type',
            'alert_type_display', 'threshold_value', 'is_active',
            'triggered_at', 'triggered_count', 'created_at'
        )
        read_only_fields = ('id', 'user', 'triggered_at', 'triggered_count', 'created_at')

    def validate_threshold_value(self, value):
        """Validate threshold value is positive."""
        if value < 0:
            raise serializers.ValidationError("Threshold value cannot be negative.")
        return value


class CreatePriceAlertSerializer(serializers.Serializer):
    """Serializer for creating price alerts."""
    symbol = serializers.CharField(max_length=50)
    alert_type = serializers.ChoiceField(choices=AlertType.choices)
    threshold_value = serializers.DecimalField(max_digits=18, decimal_places=8)

    def validate_threshold_value(self, value):
        if value < 0:
            raise serializers.ValidationError("Threshold value cannot be negative.")
        return value

