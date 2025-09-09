from django.db import models


class UserTaskStatusChoices(models.TextChoices):
    PENDING = "Pending", "PENDING"
    IN_PROGRESS = "In Progress", "IN_PROGRESS"
    COMPLETED = "Completed", "COMPLETED"
    DELETED = "Deleted", "DELETED"
