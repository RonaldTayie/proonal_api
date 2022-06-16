from django.db import models
from django.contrib.auth.admin import settings


# Create your models here.
class OccupationField(models.Model):
    name = models.CharField(max_length=50, default="")
    description = models.TextField()


class Occupation(models.Model):
    name = models.CharField(max_length=30, default="")
    field = models.ForeignKey(OccupationField, on_delete=models.DO_NOTHING)
    details = models.TextField()


class UserOccupationHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    occupation = models.ForeignKey(Occupation, on_delete=models.DO_NOTHING)
    role = models.CharField(max_length=50, default="")
    details = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()


class UserOccupation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    occupation = models.ForeignKey(Occupation, on_delete=models.DO_NOTHING)
    role = models.CharField(max_length=50, default="")
    details = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return "{}:{}".format(self.occupation.name, self.role)
