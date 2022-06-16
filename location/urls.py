from django.urls import path

from .views import *

urlpatterns = [
    path('', index, name="index"),
    path('init-world', init, name="init world"),

    # GET LOCATION
    path('countries/', Countries, name="Countries"),
    path('country/<int:pk>', getCountry, name="Get Country"),
    path('province/<int:country_pk>', getProvices, name="Get Provinces"),
    path('city/<int:province_pk>', getCities, name="Get Cities")
]
