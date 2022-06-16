from rest_framework import serializers
from .models import *


class MemberGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemberGroup
        fields = '__all__'


class GroupMemberSerializers(serializers.ModelSerializer):
    class Meta:
        model = GroupMember
        fields = '__all__'


class GroupRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupRule
        fields = '__all__'
