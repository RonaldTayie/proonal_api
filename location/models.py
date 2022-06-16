from django.db import models
import uuid

from django.conf import settings

# Country Model
class Country (models.Model):
    name = models.CharField(max_length=60,unique=True,default='')
    iso3 = models.CharField(max_length=3,unique=True,default='c3')
    iso2 = models.CharField(max_length=2,unique=True,default='c2')
    phone_code = models.CharField(max_length=20,default='+000')
    capital = models.CharField(max_length=60,default='')

    latitude = models.FloatField(default=00.000000000)
    longitude = models.FloatField(default=00.000000000)

    class Meta:
        verbose_name = "Country"
        verbose_name_plural = "Countries"

    def __str__(self):
        return self.name

# Province Model
class Province (models.Model):
    country = models.ForeignKey(Country,on_delete=models.CASCADE,)
    country_code = models.CharField(max_length=4,default='AAA',null=False,unique=False,blank=False)
    name = models.CharField(max_length=90,default='province')
    state_code = models.CharField(max_length=8,default='StCd')

    class Meta:
        verbose_name = "Province"
        verbose_name_plural ="Provinces"


    def __str__(self):
        return self.name

# City Model
class City (models.Model):
    name = models.CharField(max_length=90,null=False,default='city',blank=False)
    country = models.ForeignKey(Country,on_delete=models.CASCADE,default="",)
    province = models.ForeignKey(Province,on_delete=models.CASCADE,default="",)

    latitude = models.FloatField(default=00.000000000)
    longitude = models.FloatField(default=00.000000000)

    class Meta:
        verbose_name = "City"
        verbose_name_plural = "Cities"

    def __str__(self):
        return self.name


    
