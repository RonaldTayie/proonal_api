from rest_framework.authtoken.views import obtain_auth_token
from django.urls import path
from .views import *

urlpatterns = [
    path('', auth_overview, name="Auth View"),
    path('signin', obtain_auth_token, name="Signin"),
    path('signup', signup, name="Signup"),
    path('user', user_details, name="Auth User Data"),
    path('user/<uuid:uid>', user_details, name="Auth User Data"),

    # User Address
    path('address', UserAddress.as_view(), name="User Address"),
    path('address/<uuid:uid>', UserAddress.as_view(), name="User Address"),
    #     Connections
    path('connections/<uuid:uid>/', ListUserConnection.as_view(), name="get user connections"),
    path('connect/<str:target>', request_connection, name="request connection"),
    path('connection/<int:connectionId>', accept_connection, name="Accept connection"),

    # Following
    path('follow/<uuid:uid>?type=<str:type>', UserFollowers.as_view(), name="User Followers"),

    # Education
    path("education/<uuid:uid>", EducationView.as_view(), name="User Education"),

    # sizes
    path('size/connections/<uuid:uid>', SizeConnections, name="Size Connections"),
    path('size/follow/<uuid:uid>', SizeFollowings, name="size Followings")
]
