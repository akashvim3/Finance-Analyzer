"""
Custom permissions for DRF.
"""
from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user


class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners to access an object.
    """
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsPortfolioOwner(permissions.BasePermission):
    """
    Custom permission to only allow portfolio owners to access it.
    """
    def has_object_permission(self, request, view, obj):
        return obj.portfolio.user == request.user


class IsPremiumUser(permissions.BasePermission):
    """
    Custom permission to only allow premium users.
    """
    def has_permission(self, request, view):
        return request.user and request.user.tier in ['premium', 'professional']

