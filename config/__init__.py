"""
Initialization file for Django config module.
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Make sure Celery is imported
from .celery import app as celery_app

__all__ = ('celery_app',)

