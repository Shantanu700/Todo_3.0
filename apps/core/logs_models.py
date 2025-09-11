from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from config.defaults import DEFAULT_ON_DELETE


class UserLogs(models.Model):
    old_value = models.JSONField(null=True, default=dict)
    new_value = models.JSONField(null=True, default=dict)
    user = models.ForeignKey(
        "core.User", on_delete=DEFAULT_ON_DELETE, related_name="user_logs"
    )
    content_type = models.ForeignKey(ContentType, on_delete=DEFAULT_ON_DELETE)
    object_id = models.PositiveBigIntegerField(null=True)
    # content_object = GenericForeignKey("content_type", "object_id")

    class Meta:
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]
