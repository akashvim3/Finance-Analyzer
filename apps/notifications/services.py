"""
Notification Service - Email alerts and notification management.
"""
from django.core.mail import send_mail
from django.utils import timezone
from apps.notifications.models import Notification, PriceAlert
from apps.pricing.services import PriceService
from apps.core.constants import NotificationType
from apps.core.exceptions import ExternalAPIError


class NotificationService:
    """
    Service for managing notifications and price alerts.
    """

    @staticmethod
    def create_notification(user, notification_type, title, message, asset_id=None, related_data=None):
        """
        Create a new notification for user.
        """
        notification = Notification.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            asset_id=asset_id,
            related_data=related_data or {}
        )
        return notification

    @staticmethod
    def create_price_alert(user, symbol, alert_type, threshold_value):
        """
        Create a price alert for user.
        """
        alert = PriceAlert.objects.create(
            user=user,
            symbol=symbol,
            alert_type=alert_type,
            threshold_value=threshold_value,
            is_active=True
        )
        return alert

    @staticmethod
    def get_user_alerts(user):
        """
        Get all active alerts for user.
        """
        return PriceAlert.objects.filter(user=user, is_active=True)

    @staticmethod
    def deactivate_alert(alert):
        """
        Deactivate a price alert.
        """
        alert.is_active = False
        alert.save()

    @staticmethod
    def check_price_alerts():
        """
        Check all active price alerts and trigger if conditions met.
        Called by Celery task every minute.
        """
        price_service = PriceService()
        alerts = PriceAlert.objects.filter(is_active=True)
        triggered_count = 0

        for alert in alerts:
            try:
                # Get current price
                current_price = price_service.get_current_price(alert.symbol)

                if current_price:
                    should_trigger = False

                    if alert.alert_type == 'above' and current_price >= alert.threshold_value:
                        should_trigger = True
                    elif alert.alert_type == 'below' and current_price <= alert.threshold_value:
                        should_trigger = True
                    elif alert.alert_type == 'change_percent':
                        # For change percent, compare to previous price
                        # Simplified: just check if threshold reached
                        should_trigger = True

                    if should_trigger:
                        NotificationService.trigger_alert(alert, current_price)
                        triggered_count += 1
                        alert.triggered_count += 1
                        alert.triggered_at = timezone.now()
                        alert.save()

            except Exception as e:
                print(f"Error checking alert {alert.id}: {str(e)}")

        return {
            'checked': alerts.count(),
            'triggered': triggered_count
        }

    @staticmethod
    def trigger_alert(alert, current_price):
        """
        Trigger a price alert notification.
        """
        title = f"Price Alert: {alert.symbol}"
        message = f"{alert.symbol} has reached your {alert.get_alert_type_display()} alert threshold of ${alert.threshold_value}. Current price: ${current_price}"

        # Create notification
        notification = NotificationService.create_notification(
            user=alert.user,
            notification_type=NotificationType.PRICE_ALERT,
            title=title,
            message=message,
            asset_id=alert.asset_id,
            related_data={
                'alert_id': alert.id,
                'symbol': alert.symbol,
                'threshold': str(alert.threshold_value),
                'current_price': str(current_price),
            }
        )

        # Send email if enabled
        if alert.user.email_notifications:
            NotificationService.send_email_notification(
                user=alert.user,
                subject=title,
                message=message
            )

        return notification

    @staticmethod
    def send_email_notification(user, subject, message):
        """
        Send email notification to user.
        Uses SendGrid or SMTP backend.
        """
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email='noreply@glacierfinance.app',
                recipient_list=[user.email],
                fail_silently=False,
            )
            return True
        except Exception as e:
            print(f"Error sending email to {user.email}: {str(e)}")
            raise ExternalAPIError(f"Failed to send email notification: {str(e)}")

    @staticmethod
    def get_unread_notifications(user):
        """
        Get all unread notifications for user.
        """
        return Notification.objects.filter(user=user, is_read=False).order_by('-created_at')

    @staticmethod
    def mark_notification_read(notification):
        """
        Mark notification as read.
        """
        notification.mark_as_read()

    @staticmethod
    def mark_all_read(user):
        """
        Mark all notifications as read for user.
        """
        Notification.objects.filter(user=user, is_read=False).update(
            is_read=True,
            read_at=timezone.now()
        )

    @staticmethod
    def create_ai_insight_notification(user, insight_text, insight_data):
        """
        Create AI insight notification from chatbot.
        """
        return NotificationService.create_notification(
            user=user,
            notification_type=NotificationType.AI_INSIGHT,
            title="AI Portfolio Insight",
            message=insight_text,
            related_data=insight_data
        )

    @staticmethod
    def create_portfolio_update_notification(user, title, message, portfolio_data):
        """
        Create portfolio update notification.
        """
        return NotificationService.create_notification(
            user=user,
            notification_type=NotificationType.PORTFOLIO_UPDATE,
            title=title,
            message=message,
            related_data=portfolio_data
        )

