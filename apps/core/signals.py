import json

from django.forms import model_to_dict
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType

from apps.core.models import UserTask, UserLogs


@receiver(post_save, sender=UserTask)
def post_save_signal(sender, instance, **kwargs):
    print("Post Save")
    new_rec = json.loads(json.dumps(model_to_dict(instance), default=str))
    user_log = instance._user_log
    user_log.new_value = new_rec
    user_log.object_id = instance.id
    user_log.save()


@receiver(pre_save, sender=UserTask)
def pre_save_signal(sender, instance, **kwargs):
    print("Pre Save")
    previous_rec = sender.objects.filter(uuid=instance.uuid).first()
    content_type = ContentType.objects.get_for_model(instance)
    if previous_rec:
        old_value = json.loads(json.dumps(model_to_dict(previous_rec), default=str))
    user_log = UserLogs(
        content_type=content_type,
        user=instance.user,
        old_value=locals().get("old_value", {}),
    )
    instance._user_log = user_log
