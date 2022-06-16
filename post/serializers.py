from rest_framework import serializers
from rest_framework.fields import UUIDField

from user.serializers import UserSerializer
from .models import *


class UserPostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = UserPost
        fields = ['guid', 'title', 'content', 'has_media', 'is_public', 'pub_date', 'author']


class GroupPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupPost
        fields = '__all__'


class UserPostCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPostComment
        fields = '__all__'


class UserPostMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPostMedia
        fields = ['files', 'uid']


class GroupPostCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupPostComment
        fields = '__all__'
