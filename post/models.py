from django.db import models
import uuid
from user.models import User
from member_group.models import *


# Create your models here.
class UserPost(models.Model):
    guid = models.UUIDField(default=uuid.uuid4, blank=False, auto_created=True, )
    author = models.ForeignKey(User, on_delete=models.CASCADE, )
    title = models.CharField(max_length=50, null=False, blank=False)
    content = models.TextField()
    has_media = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    pub_date = models.DateTimeField(auto_now_add=True, auto_created=True)

    class Meta:
        verbose_name = "User Post"
        verbose_name_plural = "User Posts"

    def __str__(self):
        return self.title


class UserPostComment(models.Model):
    guid = models.UUIDField(default=uuid.uuid4, blank=False, unique=True, auto_created=True)
    post = models.ForeignKey(UserPost, on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    pub_date = models.DateTimeField(auto_now_add=True, auto_created=True)

    class Meta:
        verbose_name = "Post Comment"
        verbose_name_plural = "Post Comments"

    def __str__(self):
        return self.post


class GroupPost(models.Model):
    guid = models.UUIDField(default=uuid.uuid4(), blank=False, unique=True, auto_created=True)
    member_group = models.ForeignKey(MemberGroup, on_delete=models.CASCADE)
    group_member = models.ForeignKey(GroupMember, on_delete=models.CASCADE)
    title = models.CharField(max_length=30, null=False, blank=False)
    content = models.TextField()
    has_media = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    pub_date = models.DateTimeField(auto_now_add=True, auto_created=True)

    class Meta:
        verbose_name = "Group Post"
        verbose_name_plural = "Group Posts"

    def __str__(self):
        return self.title


class GroupPostComment(models.Model):
    guid = models.UUIDField(default=uuid.uuid4, blank=False, unique=True, auto_created=True)
    post = models.ForeignKey(GroupPost, on_delete=models.CASCADE)
    author = models.ForeignKey(GroupMember, on_delete=models.CASCADE)
    content = models.TextField()
    pub_date = models.DateTimeField(auto_now_add=True, auto_created=True)

    class Meta:
        verbose_name = "Group Post Comment"
        verbose_name = "Group Post Comments"

    def __str__(self):
        return self.post


class UserPostMedia(models.Model):
    uid = models.UUIDField(default=uuid.uuid4, blank=False, unique=True, auto_created=True)
    post = models.ForeignKey(UserPost, on_delete=models.CASCADE, blank=False)
    files = models.FileField(upload_to='user_post', )

    def __str__(self):
        return self.post.title

    class Meta:
        verbose_name = "User Post Media"
        verbose_name_plural = "User Post Media"
