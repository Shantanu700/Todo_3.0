from mailbox import Babyl
import uuid6
import json

from django.core.serializers.json import DjangoJSONEncoder
from django.forms import model_to_dict
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.gis.db import models
from django.contrib.auth.models import AbstractUser, UserManager
from django.contrib.contenttypes.models import ContentType

from apps.core.choices import UserTaskStatusChoices
from apps.core.enums import Status
from apps.core.managers import DeleteStatusManager
from apps.core.logs_models import UserLogs

from config.defaults import DEFAULT_ON_DELETE

# Create your models here.


class BaseModel(models.Model):
    BASE_MODEL_FIELDS = (
        "uuid",
        "status",
        "created_at",
        "updated_at",
    )

    uuid = models.UUIDField(default=uuid6.uuid6)
    status = models.IntegerField(default=Status.CREATED)
    created_at = models.DateTimeField(auto_now=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    objects = DeleteStatusManager()

    class Meta:
        abstract = True


class User(BaseModel, AbstractUser):
    USER_MODEL_FIELDS = BaseModel.BASE_MODEL_FIELDS + (
        "is_superuser",
        "last_login",
        "is_staff",
        "is_active",
        "date_joined",
        "groups",
        "user_permissions",
    )

    first_name = None
    last_name = None
    # username = None
    email = models.EmailField(max_length=100, null=False, blank=False, unique=True)
    name = models.CharField(max_length=50, null=True)

    objects = UserManager()

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = ["username"]


class DropDown(BaseModel):
    label = models.CharField(max_length=200)
    parent = models.ForeignKey(
        "self",
        DEFAULT_ON_DELETE,
        null=True,
        related_name="children",
    )

    def __str__(self):
        return self.label


class UserTask(BaseModel):
    user = models.ForeignKey(
        User, on_delete=DEFAULT_ON_DELETE, related_name="user_tasks"
    )
    title = models.CharField(max_length=50)
    description = models.TextField(max_length=512, null=True)
    task_status = models.CharField(
        choices=UserTaskStatusChoices, default=UserTaskStatusChoices.PENDING
    )
    deadline = models.DateTimeField(null=True)


# @receiver(post_save, sender=UserTask)
# def my_signal(sender, instance, **kwargs):
#     print(sender)
#     new_rec = json.loads(json.dumps(model_to_dict(instance), default=str))
#     user_log = instance._user_log
#     user_log.new_value = new_rec
#     user_log.object_id = instance.id
#     user_log.save()


# @receiver(pre_save, sender=UserTask)
# def some_signal(sender, instance, **kwargs):
#     print(sender)
#     previous_rec = sender.objects.filter(uuid=instance.uuid).first()
#     content_type = ContentType.objects.get_for_model(instance)
#     if previous_rec:
#         old_value = json.loads(json.dumps(model_to_dict(previous_rec), default=str))
#     user_log = UserLogs(
#         content_type=content_type,
#         user=instance.user,
#         old_value=locals().get("old_value", {}),
#     )
#     instance._user_log = user_log
