"""
URL routing for analytics app.
"""
from django.urls import path
from apps.analytics.views import AnalyticsViewSet

urlpatterns = [
    path('metrics/', AnalyticsViewSet.as_view({'get': 'metrics'}), name='metrics'),
    path('performance/', AnalyticsViewSet.as_view({'get': 'performance'}), name='performance'),
    path('risk/', AnalyticsViewSet.as_view({'get': 'risk'}), name='risk'),
    path('allocation/', AnalyticsViewSet.as_view({'get': 'allocation'}), name='allocation'),
    path('correlation/', AnalyticsViewSet.as_view({'get': 'correlation'}), name='correlation'),
    path('summary/', AnalyticsViewSet.as_view({'get': 'summary'}), name='summary'),
]

