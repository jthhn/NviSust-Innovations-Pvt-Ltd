# inventory/exceptions.py

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

def custom_exception_handler(exc, context):
    # start with DRF’s default structure
    response = exception_handler(exc, context)
    # if DRF handled it, wrap consistently
    if response is not None:
        return Response(
            data={'error': True, 'details': response.data},
            status=response.status_code
        )
    # for any unhandled error, standard 500
    return Response(
        data={'error': True, 'details': 'Internal server error'},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )
