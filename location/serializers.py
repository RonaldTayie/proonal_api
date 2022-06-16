from rest_framework import serializers
from .models import *


#
# class LocationSerializer(serializers.Serializer):
#     class Meta:
#         model=Location
#         fiels = '__all__'
#     def save(self):
#         location = Location(
#             country = self.validated_data['country'],
#             province = self.validated_data['province'],
#             city = self.validated_data['city']
#         )
#         return location

class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = '__all__'


class ProvinceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Province
        fields = '__all__'


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = '__all__'
