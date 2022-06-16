from email.policy import default
from django.db import models
from django.contrib.auth.models import UserManager, PermissionsMixin, AbstractBaseUser
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.validators import UnicodeUsernameValidator
import uuid
import datetime

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from rest_framework.authtoken.models import Token

from location.models import (Country, City, Province)


class User(AbstractBaseUser, PermissionsMixin):
    """
    An abstract base class implementing a fully featured User model with
    admin-compliant permissions.
    Username and password are required. Other fields are optional.
    """
    # Addition/Alterations 1
    uid = models.UUIDField(default=uuid.uuid4(), blank=False, unique=True, auto_created=True)
    username_validator = UnicodeUsernameValidator()

    username = models.CharField(
        _('username'),
        max_length=150,
        unique=True,
        help_text=_('Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'),
        validators=[username_validator],
        error_messages={
            'unique': _("A user with that username already exists."),
        },
    )
    first_name = models.CharField(_('first name'), max_length=150, blank=True)
    middle_name = models.CharField(_('middle name'), max_length=150, blank=True)
    last_name = models.CharField(_('last name'), max_length=150, blank=True)
    email = models.EmailField(_('email address'), blank=True, unique=True)
    gender = models.CharField(_("gender"), max_length=10, )
    dob = models.DateField(default=datetime.datetime.now(),blank=True)
    profile_img = models.ImageField(_('profile img'), upload_to="profile_img", default="avator.png")
    cover_img = models.ImageField(_('profile img'), upload_to="user_cover_img", default="cover.png")
    about_me = models.TextField()
    is_staff = models.BooleanField(
        _('staff status'),
        default=False,
        help_text=_('Designates whether the user can log into this admin site.'),
    )
    is_active = models.BooleanField(
        _('active'),
        default=True,
        help_text=_(
            'Designates whether this user should be treated as active. '
            'Unselect this instead of deleting accounts.'
        ),
    )
    date_joined = models.DateTimeField(_('date joined'), default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.first_name

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')

    def clean(self):
        super().clean()
        self.email = self.__class__.objects.normalize_email(self.email)

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = '%s %s' % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        """Return the short name for the user."""
        return self.first_name


class UserEducation(models.Model):
    uid = models.UUIDField(default=uuid.uuid4(), blank=False, unique=True, auto_created=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    institution = models.CharField(max_length=60, default="")
    institution_initials = models.CharField(max_length=20)
    course_name = models.CharField(max_length=150, default="")
    course_initials = models.CharField(max_length=30, default="")
    qualification = models.CharField(max_length=50, default="")
    start_date = models.DateField()
    end_date = models.DateField()
    is_finished = models.BooleanField(default=False)

    def __str__(self):
        return "{}:{}".format(self.institution_initials, self.qualification)


class Address(models.Model):
    uid = models.UUIDField(default=uuid.uuid4(), blank=False, unique=True, auto_created=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    line1 = models.CharField(max_length=30, default="")
    line2 = models.CharField(max_length=30, default="")
    line3 = models.CharField(max_length=30, default="")
    country = models.ForeignKey(Country, on_delete=models.DO_NOTHING)
    province = models.ForeignKey(Province, on_delete=models.DO_NOTHING)
    city = models.ForeignKey(City, on_delete=models.DO_NOTHING)
    extras = models.TextField()


class Connection(models.Model):
    uid = models.UUIDField(default=uuid.uuid4(), blank=False, unique=True, auto_created=True)
    initiator = models.ForeignKey(User, on_delete=models.DO_NOTHING)
    connect = models.ForeignKey(User, on_delete=models.DO_NOTHING,related_name="user")
    is_accepted = models.BooleanField(default=False)
    date_requested = models.DateField(auto_created=True, auto_now=True)
    date_accepted = models.DateField()

    def __str__(self):
        return "{}=>{}".format(self.initiator.first_name, self.connect.first_name)


class Following(models.Model):
    uid = models.UUIDField(default=uuid.uuid4(), blank=False, unique=True, auto_created=True)
    follower = models.ForeignKey(User, on_delete=models.CASCADE, )
    following = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name="followed")
    date_followed = models.DateField(auto_now_add=True)
    date_unfollowed = models.DateField()
    details = models.TextField()

    def __str__(self):
        return "{}=>{}".format(self.follower.first_name, self.following.first_name)


class UserSettings(models.Model):
    uid = models.UUIDField(default=uuid.uuid4(), auto_created=True, blank=False, )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_profile_public = models.BooleanField(default=True)
    is_education_public = models.BooleanField(default=True)
    is_posts_public = models.BooleanField(default=True)
    is_following_public = models.BooleanField(default=True)

    def __str__(self):
        return self.user


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_auth_token(sender, instance=None, created=False, **kwargs):
    if created:
        Token.objects.create(user=instance)
