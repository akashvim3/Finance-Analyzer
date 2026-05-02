"""
URL routing for core app (health checks, etc).
"""
from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

class HealthCheckView(APIView):
    """Health check endpoint."""
    
    def get(self, request):
        return Response({'status': 'healthy'})

urlpatterns = [
    path('', HealthCheckView.as_view(), name='health-check'),
]

