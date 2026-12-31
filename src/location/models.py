import uuid

from django.db import models


class Location(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    city = models.CharField(max_length=255)
    area = models.CharField(max_length=255)
    site = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    description = models.CharField(max_length=255)

    class Meta:
        ordering = ("city", "site")

    def __str__(self):
        return f"{self.city}, {self.area}, {self.site}, {self.address}, {self.description}"
