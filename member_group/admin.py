from django.contrib import admin
from .models import *
# Register your models here.

admin.site.register(MemberGroup)
admin.site.register(GroupMember)
admin.site.register(GroupRule)