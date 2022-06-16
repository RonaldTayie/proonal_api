from django.contrib import admin
from .models import *
# Register your models here.

admin.site.register(OccupationField)
admin.site.register(Occupation)
admin.site.register(UserOccupation)
admin.site.register(UserOccupationHistory)