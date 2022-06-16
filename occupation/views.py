from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.status import (HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST, HTTP_406_NOT_ACCEPTABLE,
                                   HTTP_500_INTERNAL_SERVER_ERROR, HTTP_403_FORBIDDEN, HTTP_201_CREATED)

from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView

from .models import *
from user.serializers import UserSerializer

# Create your views here.
@api_view(['GET'])
def index(request):
    return Response({"View": "Occupation"})


@api_view(['get'])
@permission_classes((IsAuthenticated,))
def userOccupation(request):
    auth_user = request.user
