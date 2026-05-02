"""
URL routing for news app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.news.views import NewsArticleViewSet, UserNewsPreferenceViewSet

router = DefaultRouter()
router.register(r'articles', NewsArticleViewSet, basename='newsarticle')
router.register(r'preferences', UserNewsPreferenceViewSet, basename='newspreferenceviewset')

urlpatterns = [
    path('', include(router.urls)),
]

