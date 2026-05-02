"""
Core models for the entire application.
Provides base models, mixins, and shared functionality.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    """
    Abstract base model with timestamp fields.
    Used by all other models for audit trails.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteModel(TimeStampedModel):
    """
    Abstract model with soft delete functionality.
    Objects aren't deleted, just marked as deleted.
    """
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        """Mark object as deleted without removing from DB."""
        from django.utils import timezone
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def restore(self):
        """Restore a soft-deleted object."""
        self.is_deleted = False
        self.deleted_at = None
        self.save()

    @classmethod
    def get_active(cls, *args, **kwargs):
        """Return only active (non-deleted) objects."""
        return cls.objects.filter(is_deleted=False)

