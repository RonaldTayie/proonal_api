import os
import json
from pathlib import Path

from django.shortcuts import render
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.status import (HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST, HTTP_406_NOT_ACCEPTABLE,
                                   HTTP_500_INTERNAL_SERVER_ERROR, HTTP_403_FORBIDDEN, HTTP_201_CREATED, )
from rest_framework.views import APIView
from rest_framework import generics, mixins
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.forms.models import model_to_dict
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView

# Serializer
from .serializers import *


def acc_to_dict(account=None):
    u = model_to_dict(account,
                      exclude=['id', 'password', 'user_permissions', 'is_superuser', 'is_staff', 'last_login', 'groups',
                               'username', 'dob', 'middle_name', 'is_active', 'email'])
    u['profile_img'] = account.profile_img.url
    u['cover_img'] = account.cover_img.url
    u['date_joined'] = str(account.date_joined)
    return u


# Create your views here.
@api_view(['GET'])
def index(request):
    return Response({"View": "Member/User Groups"})


@api_view(['POST'])
@permission_classes((IsAuthenticated,))
def create_group(request):
    d = request.data
    d['creator'] = request.user.id
    serializer = MemberGroupSerializer(data=d)
    if serializer.is_valid(raise_exception=True):
        serializer.save()
        return Response(status=HTTP_200_OK)
    else:
        return Response(status=HTTP_406_NOT_ACCEPTABLE)


@permission_classes((IsAuthenticated,))
@api_view(['POST'])
def join_group(request):
    group_id = request.data['group']
    user = request.user
    if GroupMember.objects.filter(member=user, uid=group_id, accepted=True).exists() is False:
        group = MemberGroup.objects.get(uid=group_id)
        join_request = GroupMember(member=user, group=group)
        GroupMember.objects.create(join_request)
        return Response(status=HTTP_200_OK)
    else:
        return Response(status=HTTP_403_FORBIDDEN)


# Add Group Rules

class group_rules(APIView):
    @permission_classes((IsAuthenticated,))
    def post(self, request, guid):
        user = request.user
        if MemberGroup.objects.exists(uid=guid, creator=user):
            serializer = GroupRuleSerializer(data=request.data)
            if serializer.is_valid():
                if serializer.save():
                    return Response(status=HTTP_200_OK)
                else:
                    return Response(status=HTTP_400_BAD_REQUEST)
            else:
                return Response(status=HTTP_400_BAD_REQUEST)
        else:
            return Response(status=HTTP_403_FORBIDDEN)

    @permission_classes((IsAuthenticated,))
    def update(self, request, uid):
        user = request.user
        if GroupRule.objects.exists(ruid=uid):
            '''
                Check if the user (Requestor) is the group creator
            '''
            rule = GroupRule.objects.get(ruid=uid)
            if rule.group.creator_id == user:
                serializer = GroupRuleSerializer(instance=rule, data=request.data)
                serializer.is_valid(raise_exception=True)
                serializer.save()
                return Response(status=HTTP_200_OK)
            else:
                return Response(status=HTTP_403_FORBIDDEN)
        else:
            return Response(status=HTTP_403_FORBIDDEN)

    @permission_classes((IsAuthenticated,))
    def delete(self, request, uid):
        user = request.user
        if GroupRule.objects.exists(ruid=uid):
            rule = GroupRule.objects.get(ruid=uid)
            if user == rule.group.creator:
                rule.delete()
                return Response(status=HTTP_200_OK)
            else:
                return Response(status=HTTP_403_FORBIDDEN)
        else:
            return Response(status=HTTP_204_NO_CONTENT)


class GroupView(APIView):
    @permission_classes((IsAuthenticated,))
    def post(self, request):
        d = request.data
        d['creator'] = request.user.id
        serializer = MemberGroupSerializer(data=d)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(status=HTTP_200_OK)
        else:
            return Response(status=HTTP_406_NOT_ACCEPTABLE)

    @permission_classes((IsAuthenticated,))
    def get(self, request, guid):
        g = MemberGroup.objects.filter(uid=guid)
        if g.exists():
            group = MemberGroup.objects.get(uid=guid)
            serializer = MemberGroupSerializer(instance=group, many=False)
            return Response(status=HTTP_200_OK, data=serializer.data)
        else:
            return Response(status=HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes((IsAuthenticated,))
def user_groups(request):
    auth_user = request.user
    joined_group_list = GroupMember.objects.filter(member=auth_user, accepted=True).order_by('-date_joined')
    created_groups = MemberGroup.objects.filter(creator=auth_user).order_by('-date_created')
    joined_groups = []
    for join in joined_group_list:
        joined_groups.append(join.group)

    joins = []
    for join in joined_groups:
        j = model_to_dict(join, exclude=['icon', 'cover_photo', 'creator'])
        j['icon'] = join.icon.url
        j['cover_photo'] = join.cover_photo.url
        j['creator'] = acc_to_dict(join.creator)
        join.append(j)
    creations = []
    for create in created_groups:
        c = model_to_dict(create, exclude=['icon', 'cover_photo', 'creator'])
        c['icon'] = create.icon.url
        c['cover_photo'] = create.cover_photo.url
        c['creator'] = acc_to_dict(create.creator)
        creations.append(c)

    '''
        to return 
        {
            creator: {
                user data
            },
            ... group data-
        }
        -Wu5VRA3%8H,zVC
    '''

    return Response(status=HTTP_200_OK, data={
        "created": creations,
        "joined": joins
    })


@api_view(['GET'])
@permission_classes((IsAuthenticated,))
def number_of_groups(request):
    groups = MemberGroup.objects.all()
    return Response(status=HTTP_200_OK, data={"number": len(groups)})


@api_view(['GET'])
@permission_classes((IsAuthenticated,))
def group_size(request, group):
    group_members = GroupMember.objects.filter(group__uid=group)
    return Response({"members": len(group_members)}, status=HTTP_200_OK)


class GetGroups(ListAPIView):
    queryset = MemberGroup.objects.all().order_by('-last_activity_date')
    serializer_class = MemberGroupSerializer
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    pagination_class = PageNumberPagination
