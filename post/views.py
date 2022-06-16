from user.models import User
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import api_view, permission_classes
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.status import (HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST, HTTP_406_NOT_ACCEPTABLE,
                                   HTTP_500_INTERNAL_SERVER_ERROR, HTTP_403_FORBIDDEN)
from rest_framework.views import APIView
from rest_framework import generics, mixins
import json
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from .models import *

from .serializers import *


# Create your views here.

@api_view(['GET'])
@permission_classes((AllowAny,))
def index(request):
    return Response({"posts": 'post endpoint'})


@api_view(['GET'])
@permission_classes((IsAuthenticated, AllowAny))
def user_post(request, post_uid):
    if not UserPost.objects.filter(uid=post_uid).exists():
        return Response(status=HTTP_204_NO_CONTENT)
    serializer = UserPostSerializer(instance=UserPost.objects.get(uid=post_uid))
    return Response(serializer.data)


class GroupPosts(ListAPIView):
    def get_queryset(self):
        return GroupPost.objects.filter(guid=self.kwargs['guid']).order_by('-pub_date')

    serializer_class = GroupPostSerializer
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    pagination_class = PageNumberPagination


class MemberGroupPosts(APIView):

    @permission_classes((IsAuthenticated, AllowAny,))
    def get(self, request, uid, guid):
        posts = UserPost.objects.all(guid=guid)
        serializer = GroupPostSerializer(instance=posts, many=False)
        return Response(serializer.data)

    @permission_classes((IsAuthenticated,))
    def post(self, request, guid):
        if not GroupMember.objects.filter(user=request.user, group__uid=guid).exists():
            return Response(status=HTTP_403_FORBIDDEN)

        post = GroupPost(*{request.body})
        print(post)
        return Response(status=HTTP_200_OK)


class UserPosts(APIView):

    @permission_classes((IsAuthenticated, AllowAny))
    def get(self, request, uid):
        if not UserPost.objects.filter(guid=uid).exists():
            return Response(status=HTTP_204_NO_CONTENT)
        serializer = UserPostSerializer(instance=UserPost.objects.get(guid=uid))
        return Response(serializer.data)

    @permission_classes((IsAuthenticated,))
    def post(self, request):
        request.data._mutable = True
        request.data['author'] = request.user
        request.data._mutable = False
        serializer = UserPostSerializer(data=request.data)
        if not serializer.is_valid(raise_exception=True):
            return Response(status=HTTP_400_BAD_REQUEST)
        d = request.data
        public = False
        if d['is_public'] == 'true':
            public = True
        hm = False
        if d['has_media'] == 'true':
            hm = True
        post = UserPost.objects.create(is_public=public, author=request.user, has_media=hm, content=d['content'],
                                       title=d['title'], )
        if hm == True:
            for f in request.FILES:
                UserPostMedia.objects.create(post=post, files=request.FILES[f], uid=uuid.uuid4())
        return Response(data=serializer.data)


class ListUserPosts(ListAPIView):

    def get_queryset(self):
        if not User.objects.filter(uid=self.kwargs['uid']).exists():
            return []
        return UserPost.objects.filter(author=User.objects.get(uid=self.kwargs['uid'])).order_by('-pub_date')

    serializer_class = UserPostSerializer
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    pagination_class = PageNumberPagination


@api_view(['GET'])
@permission_classes((IsAuthenticated, AllowAny))
def userPostMedia(request, post_id):
    if not UserPost.objects.filter(guid=post_id).exists():
        return Response(status=HTTP_204_NO_CONTENT)
    post = UserPost.objects.get(guid=post_id)
    media = UserPostMedia.objects.filter(post=post)
    serializer = UserPostMediaSerializer(instance=media, many=True)
    return Response(serializer.data)
