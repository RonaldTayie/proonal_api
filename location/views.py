from location.models import Country, Province, City
import os
import json
from pathlib import Path

from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.status import (HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST, HTTP_406_NOT_ACCEPTABLE,
                                   HTTP_500_INTERNAL_SERVER_ERROR, HTTP_403_FORBIDDEN, HTTP_201_CREATED)
from rest_framework.views import APIView
from rest_framework import generics, mixins
from django.contrib.auth.models import Group
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from django.forms.models import model_to_dict

# Serializers
from .serializers import *

@api_view(['GET'])
def index(request):
    return Response(
        {
            "Path": "/location",
            "routes": {
                "countries": {
                    "description": "list all th countries"
                },
                "country": {
                    "description": "Get Country by ID (1 - 250)",
                    "Params": {
                        "type": "int",
                        "value": "Country primary key / id"

                    }
                },
                "province": {
                    "description": "Get a list of provinces in a specified",
                    "Params": {
                        "type": "int",
                        "value": "Country primary key / id"

                    }
                },
                "city": {
                    "description": "Get a list of cities",
                    "Params": {
                        "type": "int",
                        "value": "Province primary key / id"
                    }
                }
            }
        }
    )

@api_view(['GET'])
def Countries(request):
    countries = Country.objects.all()
    if countries.exists():
        cnts = []
        for country in countries:
            cnts.append(model_to_dict(country))
        return Response(cnts,status=HTTP_200_OK)

    else:
        return Response(status=HTTP_204_NO_CONTENT)


@api_view(['GET'])
def getCountry(request, pk):
    country = Country.objects.get(id=pk)
    return Response(model_to_dict(country))


@api_view(['GET'])
def getProvices(request, country_pk):
    provinces = Province.objects.filter(country=country_pk)
    p = []
    for province in provinces:
        p.append(model_to_dict(province))
    return Response(p)


@api_view(['GET'])
def getCities(request, province_pk):
    cities = City.objects.all().filter(province=province_pk)
    c = []
    for city in cities:
        c.append(model_to_dict(city))
    return Response(c)


# ========================================================================


def loadCountry(country_file):
    f = open(file=country_file, encoding='utf-8')
    json_data = json.load(f)
    countries = []
    for country in json_data:
        model = {
            'name': country['name'],
            'iso3': country['iso3'],
            'iso2': country['iso2'],
            'phone_code': country['phone_code'],
            'capital': country['capital'],
            'latitude': country['latitude'],
            'longitude': country['longitude']
        }
        # print(model)
        countries.append(Country(**model))
    Country.objects.bulk_create(countries, batch_size=999)


def loadStates(states_file):
    f = open(file=states_file, encoding='utf-8')
    json_data = json.load(f)
    provinces = []
    for country in json_data:
        c = Country.objects.get(iso2=country['country_code'])
        model = {
            'country': c,
            'country_code': country['country_code'],
            'name': country['name'],
            'state_code': str(country['state_code']),
        }
        # print(model)
        provinces.append(Province(**model))
    Province.objects.bulk_create(provinces, batch_size=999)


def loadCities(cities_file):
    f = open(file=cities_file, encoding='utf-8')
    json_data = json.load(f)
    cities = []
    for index, city in enumerate(json_data):
        cnt = Country.objects.get(iso2=city['country_code'])
        code = str(city['state_code'])
        province = Province.objects.get(state_code=code, country=cnt)
        model = {
            'name': city['name'],
            'country': cnt,
            'province': province,
            'latitude': city['latitude'],
            'longitude': city['longitude']
        }
        cities.append(City(**model))

    # print("Saving : {}".format(len(cities)))
    City.objects.bulk_create(cities, batch_size=999)


@api_view(['GET'])
@permission_classes((AllowAny,))
def init(request):
    init_dir = os.path.join(os.path.dirname(__file__), 'init')

    country_file = os.path.join(init_dir, 'countries.json')
    states_file = os.path.join(init_dir, 'states.json')
    cities_file = os.path.join(init_dir, 'cities.json')

    if len(Country.objects.all()) < 1:
        print("==========================================================")
        print("========== C   O   U   N   T   R   I   E   S==============")
        # Countries
        loadCountry(country_file)

    if len(Country.objects.all()) > 1 and len(Province.objects.all()) < 1:
        print("==========================================================")
        print("=============    S   T   A   T   E   S   =================")
        # States/Provices
        # Province.objects.all()
        loadStates(states_file)

    if len(Country.objects.all()) and len(Province.objects.all()) > 1 and len(City.objects.all()) < 1:
        print("==========================================================")
        print("===============  C   I   T   I   E   S====================")
        # Cities
        loadCities(cities_file)

    return Response([])
