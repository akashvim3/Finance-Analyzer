"""
Custom exceptions for the Glacier Finance API.
"""
from rest_framework import status
from rest_framework.exceptions import APIException


class ValidationError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid input provided.'
    default_code = 'invalid_input'


class ResourceNotFound(APIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'The requested resource was not found.'
    default_code = 'not_found'


class InsufficientPermission(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = 'You do not have permission to access this resource.'
    default_code = 'permission_denied'


class ExternalAPIError(APIException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = 'Error communicating with external service.'
    default_code = 'external_error'


class PortfolioError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Error processing portfolio operation.'
    default_code = 'portfolio_error'

