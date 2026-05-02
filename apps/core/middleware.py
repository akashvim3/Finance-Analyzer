"""
Middleware for Portfolio Analyzer SaaS.
"""
import logging
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse

logger = logging.getLogger(__name__)


class APIErrorHandlerMiddleware(MiddlewareMixin):
    """
    Handle API errors and format responses consistently.
    """
    def process_exception(self, request, exception):
        """Process exceptions and return JSON response."""
        if request.path.startswith('/api/'):
            logger.error(f"API Exception: {str(exception)}", exc_info=True)
            return JsonResponse({
                'error': 'Internal Server Error',
                'message': str(exception) if __debug__ else 'An error occurred'
            }, status=500)
        return None


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Log all requests for monitoring and debugging.
    """
    def process_request(self, request):
        """Log incoming request."""
        if request.path.startswith('/api/'):
            logger.info(
                f"{request.method} {request.path}",
                extra={
                    'user': request.user.email if request.user.is_authenticated else 'Anonymous',
                    'ip': self.get_client_ip(request)
                }
            )
        return None

    @staticmethod
    def get_client_ip(request):
        """Get client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

