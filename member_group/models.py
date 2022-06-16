import datetime
import uuid

from django.utils.timezone import timezone
from django.db import models
from django.conf import settings

# Create your models here.
class MemberGroup(models.Model):
    uid = models.UUIDField(default=uuid.uuid4, blank=False, unique=True, auto_created=True)
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING)
    name = models.CharField(max_length=50, default="")
    icon = models.ImageField(upload_to="group_icons", default="group_icons/group_icon.png")
    cover_photo = models.ImageField(upload_to="group_icons", default="group_cover_photo/Cover1.png")
    description = models.TextField()
    date_created = models.DateField(auto_now=True)
    is_private = models.BooleanField(default=False)
    date_ended = models.DateField(auto_now=True, auto_created=True)
    last_activity_date = models.DateTimeField(auto_created=True, auto_now_add=True)

    def __str__(self):
        return self.name


class GroupMember(models.Model):
    group = models.ForeignKey(MemberGroup, on_delete=models.CASCADE)
    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    accepted = models.BooleanField(default=False)
    date_joined = models.DateField()
    date_left = models.DateField()

    def __str__(self):
        return self.group.name


class GroupRule(models.Model):
    ruid = models.UUIDField(default=uuid.uuid4, blank=False, unique=True, auto_created=True)
    group = models.ForeignKey(MemberGroup, on_delete=models.CASCADE)
    rule = models.CharField(max_length=45, default="")
    details = models.CharField(max_length=100)

    def __str__(self):
        return "{}: {}".format(self.group.name, self.rule)
