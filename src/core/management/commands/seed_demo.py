from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from location.models import Location
from pettycash_account.models import PettyCashAccount
from transaction.models import PettyCashTransaction, PurchaseCategory

EMAIL = "admin@example.com"
PASSWORD = "pettycash-demo-123"


class Command(BaseCommand):
    help = "Load sample data and a demo admin. Development only."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo creates a known password and only runs with DEBUG=True.")

        call_command("loaddata", "location", "account-group", "account", "purchase-category")

        user = User.objects.filter(username="admin").first()
        if user is None:
            user = User.objects.create_superuser("admin", EMAIL, PASSWORD, first_name="Demo")
        EmailAddress.objects.get_or_create(
            user=user, email=user.email, defaults={"verified": True, "primary": True}
        )

        if not PettyCashTransaction.objects.exists():
            today = timezone.localdate()
            accounts = list(PettyCashAccount.objects.order_by("name"))
            categories = list(PurchaseCategory.objects.order_by("name"))
            locations = list(Location.objects.order_by("site"))
            for index in range(18):
                month = (index % today.month) + 1
                PettyCashTransaction.objects.create(
                    date=today.replace(month=month, day=min(index + 1, today.day)),
                    amount=150_000 + index * 35_000,
                    description=f"Sample transaction {index + 1}",
                    type="income" if index % 5 == 0 else "expense",
                    account=accounts[index % len(accounts)],
                    category=categories[index % len(categories)],
                    location=locations[index % len(locations)],
                    user=user,
                )
        self.stdout.write(self.style.SUCCESS(f"Demo data ready. Sign in as {EMAIL}."))
