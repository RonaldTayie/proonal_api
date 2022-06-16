from django.urls import path
from .views import *
urlpatterns = [
    path('', index, name="index"),
    path('usergroups', user_groups, name="user groups"),
    path('groups', GetGroups.as_view(), name='get groups'),
    path('group/<str:guid>', GroupView.as_view(), name="GetGroup"),
    path("group", GroupView.as_view(), name="Create Group"),
    path('size/<uuid:group>', group_size, name="Group Size"),
    path('size', number_of_groups, name="number of groups"),
    path('join', join_group, name="join group")
]
