"""
URL routing for chatbot app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.chatbot.views import ChatSessionViewSet

router = DefaultRouter()
router.register(r'sessions', ChatSessionViewSet, basename='chatsession')

urlpatterns = [
    path('', include(router.urls)),
]

