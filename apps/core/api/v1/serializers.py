from os import read, write
from attr import field
from rest_framework import serializers

from base.api.v1.serializers import BaseSerializer

from apps.core.models import DropDown, User, UserTask

# Write your serializers here


class DropDownSerializer(BaseSerializer):

    class Meta:
        model = DropDown
        fields = "__all__"


class LoginSerializer(BaseSerializer):

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = "__all__"

    def create(self, validated_data):

        user = User.objects.create(**validated_data)
        user.set_password(validated_data.get("password"))
        user.save()
        return user


class TaskSerializer(BaseSerializer):

    class Meta:
        model = UserTask
        fields = "__all__"
