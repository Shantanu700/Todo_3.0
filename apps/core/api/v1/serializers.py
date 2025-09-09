from os import read
from attr import field
from rest_framework import serializers

from base.api.v1.serializers import BaseSerializer

from apps.core.models import DropDown, User

# Write your serializers here


class DropDownSerializer(BaseSerializer):

    class Meta:
        model = DropDown
        fields = "__all__"


class LoginSerializer(BaseSerializer):

    class Meta:
        model = User
        fields = "__all__"

    def create(self, validated_data):

        user = User.objects.create(**validated_data)
        user.set_password(validated_data.get("password"))
        user.save()
        return user
