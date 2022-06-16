from django.contrib import admin
from .models import *

# Register your models here.

admin.site.register(UserPost)
admin.site.register(GroupPost)
admin.site.register(UserPostComment)
admin.site.register(GroupPostComment)
admin.site.register(UserPostMedia)
