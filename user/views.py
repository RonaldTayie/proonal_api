from django.shortcuts import render
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import api_view, permission_classes
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.status import (HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST, HTTP_406_NOT_ACCEPTABLE,
                                   HTTP_500_INTERNAL_SERVER_ERROR, HTTP_403_FORBIDDEN)
from rest_framework.views import APIView
from rest_framework import generics, mixins
from django.contrib.auth.models import Group
import json
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.authtoken.models import Token
from .serializers import *
from django.forms.models import model_to_dict
from .models import *

from .decorators import *

'''
ACCOUNT CONVERSION START
Convert and instance of the account model to a dictionary
exculde the following fields ['password','user_permissions','is_superuser','is_staff','last_login']
'''


def acc_to_dict(account=None):
    u = model_to_dict(account, exclude=['id', 'password', 'user_permissions', 'is_superuser', 'is_staff', 'last_login',
                                        'groups'])
    u['profile_img'] = account.profile_img.url
    u['cover_img'] = account.cover_img.url
    u['date_joined'] = str(account.date_joined)
    return u


'''
ACCOUNT CONVERSION END
'''


# Signup View
@api_view(['POST'])
@permission_classes((AllowAny,))
def signup(request):
    if request.method == 'POST':
        serializer = UserSerializer(data=request.data)
        data = {}
        if serializer.is_valid():
            if serializer.validate_password and serializer.validate_password2:
                account = serializer.save()
                data = {
                    'email': account.email,
                    'username': account.username,
                }
                data['response'] = "Signup Success"
                token = Token.objects.get(user=account).key
                data['Token'] = token
                return Response(data)
            else:
                return Response({"error": 1, "msg": "Passwords error"}, status=500)
        else:
            print("Data is invalid")
            data = serializer.errors
        return Response(data)


@api_view(['GET'])
@permission_classes((IsAuthenticated,))
def user_details(request, uid=None):
    user = request.user
    if uid is not None:
        user = User.objects.get(uid=uid)
    user = acc_to_dict(user)
    return Response(user)


@api_view(['GET'])
def auth_overview(request):
    sheet = {
        "Account": {
            "signIn": "signIn",
            "signUp": "signUp",
        }
    }
    return Response(sheet)


# User Address Details

class UserAddress(APIView):
    @permission_classes((IsAuthenticated,))
    def get(self, request, uid):
        selected_user = User.objects.get(uid=uid)
        if not User.objects.filter(uid=uid).exists():
            return Response(status=HTTP_204_NO_CONTENT)
        if not Address.objects.filter(user=selected_user).exists():
            return Response(status=HTTP_204_NO_CONTENT)
        addr = Address.objects.get(user=selected_user)
        serializer = UserAddressSerializer(instance=addr)
        return Response(serializer.data)

    @permission_classes((IsAuthenticated,))
    def post(self, request):
        request.POST._mutable = True
        request.data['user'] = request.user.id
        serializer = UserAddressSerializer(data=request.data)
        if not serializer.is_valid(raise_exception=True):
            return Response(status=HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data, status=HTTP_200_OK)

    @permission_classes((IsAuthenticated,))
    def update(self, request):
        data = request.data
        Address.objects.update(user=request.user, data=data)
        return Response(status=HTTP_200_OK, data=model_to_dict(Address.objects.get(user=request.user)))


# Following management

class UserFollowers(APIView):
    def get(self, request, uid):
        user = User.objects.filter(uid=uid)
        if user.exists() == False:
            return Response(status=HTTP_204_NO_CONTENT)
        followers_check = Following.objects.filter(following=user)
        if followers_check.exists():
            followers = Following.objects.get(following=user)
            serializer = FollowingSerializer(data=followers, many=True)
            return Response(status=HTTP_200_OK, data=serializer.data)
        else:
            return Response(status=HTTP_204_NO_CONTENT)


# Following List
class FollowList(ListAPIView):
    serializer_class = FollowingSerializer
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    pagination_class = PageNumberPagination

    def get_queryset(self, request):
        print(request)
        if not User.objects.filter(uid=self.kwargs['uid']).exists():
            return []
        return Following.objects.all()


class ListUserConnection(ListAPIView):
    serializer_class = ConnectionSerializer
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    pagination_class = PageNumberPagination

    def get_queryset(self, request):
        uid = self.kwargs['uid']
        selected_user = User.objects.filter(uid=uid)
        if not Connection.objects.filter(initiator=selected_user).exists() and not Connection.objects.filter(
                connect=selected_user).exists():
            return []
        initiated = Connection.objects.get(initiator=selected_user, is_accepted=True)
        received = Connection.objects.get(connect=selected_user, is_accepted=True)
        connections = [initiated, received]
        return connections


# Education
class EducationView(APIView):
    def get(self, request, uid):
        if not User.objects.filter(uid=uid).exists():
            return Response(status=HTTP_204_NO_CONTENT)
        user = User.objects.get(uid=uid)
        if not UserEducation.objects.filter(user=user).exists():
            return Response(status=HTTP_204_NO_CONTENT)
        education_query = UserEducation.objects.filter(user=user)
        education = []
        for ed in education_query:
            education.append(model_to_dict(ed, exclude=['user', 'id']))
        return Response(education)

    def post(self, request, uid):
        request.POST._mutable = True
        data = request.data
        if request.user.uid != uid:
            return Response(status=HTTP_403_FORBIDDEN)
        data['user'] = request.user.id
        serializer = UserEducationSerializer(data=data, many=False)
        if not serializer.is_valid(raise_exception=True):
            return Response(status=HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data, status=HTTP_200_OK)


# Connections
@permission_classes((IsAuthenticated,))
@api_view(['GET'])
def get_connections(request, uid):
    user = User.objects.filter(uid=uid)
    if not user.exists():
        return Response(status=HTTP_204_NO_CONTENT)
    initiated = Connection.objects.filter(initiator=user)
    connected = Connection.objects.filter(connect=user)

    connections = []

    if initiated.exists():
        connections.append(initiated)
    if connected.exists():
        connections.append(connected)

    if connections != None:
        serializer = ConnectionSerializer(data=connections, many=True)
        return Response(status=HTTP_200_OK, data=serializer.data)
    else:
        return Response(status=HTTP_204_NO_CONTENT)


@permission_classes((IsAuthenticated,))
@api_view(['GET'])
def request_connection(request, target):
    return Response(status=HTTP_200_OK)


@api_view(['GET'])
def SizeConnections(request, uid):
    user = User.objects.get(uid=uid)
    if not User.objects.filter(uid=uid).exists():
        return Response(status=HTTP_204_NO_CONTENT)
    initiated = Connection.objects.filter(initiator=user)
    connected = Connection.objects.filter(connect=user)
    length = len(initiated) + len(connected)
    return Response({'size': length})


@api_view(['GET'])
def SizeFollowings(request, uid):
    user = User.objects.get(uid=uid)
    if not User.objects.filter(uid=uid).exists():
        return Response(status=HTTP_204_NO_CONTENT)
    following = Following.objects.filter(follower=user)
    followers = Following.objects.filter(following=user)
    follower_serializer = FollowingSerializer(instance=followers, many=True)
    following_serializer = FollowingSerializer(instance=following, many=True)

    return Response({
        'followers': len(follower_serializer.data),
        'following': len(following_serializer.data)
    })


@permission_classes((IsAuthenticated,))
@api_view(['UPDATE'])
def accept_connection(request, ConnectionId):
    return Response(status=HTTP_200_OK)
