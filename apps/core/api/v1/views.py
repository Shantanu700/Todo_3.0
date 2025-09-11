import base64

from email.policy import default
from multiprocessing import context
from pyexpat import model
from turtle import distance
from typing import Dict, Required
from urllib import request

from django.contrib.contenttypes.models import ContentType
from django.contrib.auth import authenticate, login, logout
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
from django.db.models.signals import post_save

from pkg_resources import require
from redis import AuthenticationError
from rest_framework import status
from rest_framework.response import Response
from rest_framework import serializers
from rest_framework import viewsets

from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
    OpenApiExample,
    inline_serializer,
)
from drf_spectacular.types import OpenApiTypes
from yaml import serialize

from base.api.v1.views import BaseAV
from base.api.v1.decorators import extend_schema_response

from apps.core.api.v1.serializers import (
    DropDownSerializer,
    LoginSerializer,
    TaskSerializer,
)

from apps.core.models import UserLogs
from apps.core.models import BaseModel, User, DropDown, UserTask
from apps.core.enums import Status

# Write your views here


class DropdownAV(BaseAV):

    authentication = False

    @extend_schema(
        request=DropDownSerializer,
    )
    def post(self, request):
        data = request.data
        serializer = DropDownSerializer(
            data=data, exclude=BaseModel.BASE_MODEL_FIELDS + ("parent")
        )
        if serializer.is_valid():
            serializer.save()
            return Response({"msg": "Dropdown Saved"})
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                "uuid",
                OpenApiTypes.UUID,
            ),
        ]
    )
    def get(self, request):
        data = request.query_params
        dropdowns = DropDown.objects.filter(
            parent=DropDown.objects.get(uuid=data.get("uuid"))
        )
        serializer = DropDownSerializer(
            dropdowns, many=True, exclude=BaseModel.BASE_MODEL_FIELDS
        )
        return Response(serializer.data)


class LoginAV(BaseAV):
    "Login/Logout API View"

    authentication = {
        "post": False,
    }

    def decrypt_auth(self, meta_info) -> None | Dict:
        print(meta_info)
        header, data = meta_info.split(" ")
        if header != "Basic":
            return None
        decrypted_auth = base64.b64decode(data).decode("utf-8")
        credentials = decrypted_auth.split(":")
        print(credentials)
        return {
            "email": credentials[0],
            "password": credentials[1],
        }

    @extend_schema_response(type=LoginSerializer(exclude=User.USER_MODEL_FIELDS))
    def get(self, request):
        serializer = LoginSerializer(
            instance=request.user,
            exclude=User.USER_MODEL_FIELDS,
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema_response(type=LoginSerializer(exclude=User.USER_MODEL_FIELDS))
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="Authorization",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.HEADER,
                required=True,
                examples=[
                    OpenApiExample(
                        name="User Authentication",
                        value="Basic ZXJwQGtpZXQuZWR1OkBlcnA=",
                        summary="base64 encoded credentials are required",
                        description="",
                    )
                ],
            )
        ]
    )
    def post(self, request):
        auth_data = request.META.get("HTTP_AUTHORIZATION")
        credentials = self.decrypt_auth(auth_data)
        user = authenticate(request, **credentials)
        if user is not None:
            login(request, user)
            response = {
                "msg": "Login Successfull.",
            }
            return Response(response, status=status.HTTP_201_CREATED)
        response = {
            "msg": "Invalid Credentials.",
        }
        return Response(response, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        logout(request)
        response = {
            "msg": "Logout successfull.",
        }
        return Response(response, status=status.HTTP_200_OK)


class TaskAV(BaseAV):

    @extend_schema_response(type=TaskSerializer(many=True, exclude=["updated_at"]))
    def get(self, request):
        tasks = request.user.user_tasks.all()
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)

    @extend_schema_response(
        type=inline_serializer(
            name="TaskPostSerializer",
            fields={"msg": serializers.CharField(default="Task Added")},
        )
    )
    @extend_schema(
        request=TaskSerializer(exclude=["user"], exclude_base=False),
    )
    def post(self, request):
        data = request.data
        data = data.copy()
        data["user"] = request.user.id
        serializer = TaskSerializer(data=data)
        # usertask = UserTask(title=data.get("title"), user=request.user)
        # usertask.save()
        if serializer.is_valid():
            instance = serializer.save()
            content_type = ContentType.objects.get_for_model(instance)
            # user_logs = UserLogs.objects.create(
            #     # content_object=isntance,
            #     content_type=content_type,
            #     object_id=instance.id,
            #     new_value=serializer.data,
            #     user=request.user,
            # )
            # user_logs.save()
            return Response({"msg": "Task Added"}, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        request=TaskSerializer(exclude=["user"], exclude_base=False),
    )
    def put(self, request):
        data = request.data
        data = data.copy()
        uuid = data.pop("uuid", None)
        if not request.user.user_tasks.filter(uuid=uuid).exists():
            return Response(
                {"msg": "Task Not Found"}, status=status.HTTP_400_BAD_REQUEST
            )
        task = request.user.user_tasks.get(uuid=uuid)
        old_value = TaskSerializer(task).data
        content_type = ContentType.objects.get_for_model(task)
        serializer = TaskSerializer(task, data=data, partial=True)
        if serializer.is_valid():
            instance = serializer.save()
            # user_logs = UserLogs.objects.create(
            #     object_id=instance.id,
            #     content_type=content_type,
            #     old_value=old_value,
            #     new_value=serializer.data,
            #     user=request.user,
            # )
            # user_logs.save()
            return Response({"msg": "Task Updated"})
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        data = request.data
        data = data.copy()
        uuid = data.pop("uuid", None)
        if not request.user.user_tasks.filter(uuid=uuid).exists():
            return Response(
                {"msg": "Task Not Found"}, status=status.HTTP_400_BAD_REQUEST
            )
        task = request.user.user_tasks.get(uuid=uuid)
        old_value = TaskSerializer(task).data
        content_type = ContentType.objects.get_for_model(task)
        serializer = TaskSerializer(task, data={"status": Status.DELETED}, partial=True)
        if serializer.is_valid():
            instance = serializer.save()
            # user_logs = UserLogs.objects.create(
            #     object_id=instance.id,
            #     content_type=content_type,
            #     old_value=old_value,
            #     new_value=serializer.data,
            #     user=request.user,
            # )
            # user_logs.save()

            return Response({"msg": "Task Deleted"})
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
