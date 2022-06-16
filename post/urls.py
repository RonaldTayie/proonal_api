from django.urls import path
from .views import *
import uuid

urlpatterns = [
    path('', index, name="PostIndex"),
    path('<uuid:post_uid>', user_post, name="Open Post"),
    path('user/', UserPosts.as_view(), name=""),
    path('user/<uuid:uid>', ListUserPosts.as_view(), name="User Posts"),
    path('group/<uuid:guid>', GroupPosts.as_view(), name="Group Posts"),
    path('user/media/<uuid:post_id>', userPostMedia, name="User Post Media"),
    # path('')
]
