import uuid

from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

from location.models import Location
from pettycash_account.models import PettyCashAccount

RECEIPT_EXTENSIONS = ("jpg", "jpeg", "png", "gif", "webp", "pdf")


class PurchaseCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=255)
    description = models.CharField(max_length=255)

    class Meta:
        ordering = ("name",)
        verbose_name_plural = "purchase categories"

    def __str__(self):
        return self.name


class PettyCashTransaction(models.Model):
    class Type(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    amount = models.IntegerField()
    description = models.CharField(max_length=255)
    type = models.CharField(max_length=255, choices=Type.choices)
    account = models.ForeignKey(PettyCashAccount, on_delete=models.CASCADE)
    category = models.ForeignKey(PurchaseCategory, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    receipt = models.FileField(
        max_length=255,
        upload_to="receipts/%Y/%m/",
        null=True,
        blank=True,
        validators=[FileExtensionValidator(RECEIPT_EXTENSIONS)],
    )

    class Meta:
        ordering = ("-date", "id")

    def __str__(self):
        return f"{self.type} - {self.amount}"
