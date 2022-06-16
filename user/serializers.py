from rest_framework import serializers
from django.contrib.auth.models import Group
from django.conf import settings

from location.serializers import (CitySerializer, ProvinceSerializer, CountrySerializer, )
from .models import *


class UserSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    class Meta:
        model = User
        fields = ['uid', 'email', 'username', 'password', 'password2', 'first_name', 'middle_name', 'last_name',
                  'gender', 'profile_img']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate_password(self, value):
        if len(value) < getattr(settings, 'PASSWORD_MIN_LENGTH', 8):
            raise serializers.ValidationError(
                "Password should be at least %s characters long." % getattr(settings, 'PASSWORD_MIN_LENGTH', 8)
            )
        return value

    def validate_password2(self, value):
        data = self.get_initial()
        password = data.get('password')
        if password != value:
            raise serializers.ValidationError("Passwords doesn't match.")
        return value

    def save(self):
        acc = User(
            email=self.validated_data['username'],
            username=self.validated_data['username'],
            first_name=self.validated_data['first_name'],
            last_name=self.validated_data['last_name'],
        )
        acc.set_password(self.validated_data['password'])
        acc.save()
        return acc


# Following Serializer
class FollowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Following
        fields = '__all__'


# Connection Serializer
class ConnectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Connection
        fields = '__all__'


class UserAddressSerializer(serializers.ModelSerializer):
    city = CitySerializer(read_only=True)
    country = CountrySerializer(read_only=True)
    province = ProvinceSerializer(read_only=True)

    class Meta:
        model = Address
        fields = ['line1', 'line2', 'line3', 'extras', 'user', 'city', 'province', 'country', ]


class UserEducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserEducation
        fields = '__all__'
