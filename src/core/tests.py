import json
import tempfile
from datetime import date

from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import AnonymousUser, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from core.templatetags.pettycash import rupiah
from dashboard.services import yearly_summary
from location.models import Location
from pettycash_account.models import PettyCashAccount, PettyCashGroup
from report.services import build_report
from transaction.consumers import NotificationConsumer
from transaction.models import PettyCashTransaction, PurchaseCategory

HTMX = {"HX-Request": "true", "HX-Target": "results"}
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


class Fixtures(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("demo", "demo@example.com", "demo-pass-123")
        group = PettyCashGroup.objects.create(name="Stores", description="Stores")
        cls.account = PettyCashAccount.objects.create(
            name="Main", balance=1_000_000, description="Main", group=group
        )
        cls.category = PurchaseCategory.objects.create(name="Office", description="Office")
        cls.location = Location.objects.create(
            city="Denpasar", area="Renon", site="HQ", address="Jl. A", description="Office"
        )

    def make_transaction(self, **overrides):
        values = {
            "date": date(2026, 3, 4),
            "amount": 25_000,
            "description": "Paper",
            "type": "expense",
            "account": self.account,
            "category": self.category,
            "user": self.user,
            "location": self.location,
        }
        return PettyCashTransaction.objects.create(**values | overrides)

    def transaction_data(self, **overrides):
        values = {
            "date": "2026-03-04",
            "amount": "1.250.000",
            "type": "expense",
            "account": self.account.pk,
            "category": self.category.pk,
            "user": self.user.pk,
            "location": self.location.pk,
            "description": "Printer",
        }
        return values | overrides


@override_settings(STORAGES=STORAGES, MEDIA_ROOT=tempfile.mkdtemp())
class PageTests(Fixtures):
    def test_pages_need_a_login(self):
        for name in ("dashboard", "location", "transaction", "report", "profile", "notifications"):
            with self.subTest(name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 302)
                self.assertIn("/accounts/login/", response["Location"])

    def test_pages_render(self):
        self.client.force_login(self.user)
        self.make_transaction()
        names = ("dashboard", "location", "pettycash_account", "transaction", "report", "profile")
        for name in (*names, "notifications"):
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_login_page_renders(self):
        self.assertContains(self.client.get(reverse("account_login")), "auth-card")

    def test_search_returns_only_the_table(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("location"), {"q": "nowhere"}, headers=HTMX)
        self.assertContains(response, "No locations found")
        self.assertNotContains(response, "<html")

    def test_location_crud(self):
        self.client.force_login(self.user)
        data = {"city": "Ubud", "area": "A", "site": "S", "address": "B", "description": "C"}
        response = self.client.post(reverse("location_create"), data)
        self.assertEqual(response.status_code, 204)
        self.assertIn("crud:saved", json.loads(response["HX-Trigger"]))
        location = Location.objects.get(city="Ubud")
        self.client.post(reverse("location_update", args=[location.pk]), data | {"city": "Kuta"})
        location.refresh_from_db()
        self.assertEqual(location.city, "Kuta")
        self.client.post(reverse("location_delete", args=[location.pk]))
        self.assertFalse(Location.objects.filter(pk=location.pk).exists())

    def test_account_balance_accepts_separators(self):
        self.client.force_login(self.user)
        data = {
            "name": "New",
            "balance": "2.500.000",
            "description": "D",
            "group": self.account.group.pk,
        }
        self.assertEqual(
            self.client.post(reverse("pettycash_account_create"), data).status_code, 204
        )
        self.assertEqual(PettyCashAccount.objects.get(name="New").balance, 2_500_000)

    def test_receipt_survives_an_edit_without_a_new_file(self):
        self.client.force_login(self.user)
        upload = SimpleUploadedFile("r.png", b"\x89PNG data", content_type="image/png")
        response = self.client.post(
            reverse("transaction_create"), self.transaction_data(receipt=upload)
        )
        self.assertEqual(response.status_code, 204)
        transaction = PettyCashTransaction.objects.get()
        self.assertEqual(transaction.amount, 1_250_000)

        url = reverse("transaction_update", args=[transaction.pk])
        self.client.post(url, self.transaction_data(description="Changed"))
        transaction.refresh_from_db()
        self.assertEqual(transaction.description, "Changed")
        self.assertTrue(transaction.receipt)

        served = self.client.get(reverse("transaction_receipt", args=[transaction.pk]))
        self.assertEqual(served.content, b"\x89PNG data")
        self.assertEqual(served["Content-Type"], "image/png")

    def test_receipt_rejects_other_file_types(self):
        self.client.force_login(self.user)
        upload = SimpleUploadedFile("x.html", b"<script></script>")
        response = self.client.post(
            reverse("transaction_create"), self.transaction_data(receipt=upload)
        )
        self.assertContains(response, "invalid-feedback")
        self.assertFalse(PettyCashTransaction.objects.exists())

    def test_report_pdf(self):
        self.client.force_login(self.user)
        self.make_transaction(description="<b>unescaped & raw")
        response = self.client.get(reverse("report_pdf", args=["monthly"]), {"date": "2026-03-04"})
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))


class ServiceTests(Fixtures):
    def test_yearly_summary(self):
        self.make_transaction(type="income", amount=300_000)
        self.make_transaction(amount=100_000)
        self.assertEqual(
            yearly_summary(2026),
            {
                "total_income": 300_000,
                "total_expense": 100_000,
                "opening_balance": 800_000,
                "closing_balance": 1_000_000,
            },
        )

    def test_report_counts_each_balance_once(self):
        self.make_transaction()
        self.make_transaction()
        report = build_report("weekly", date(2026, 3, 4), None)
        self.assertEqual(report.opening_balance, 1_000_000)
        self.assertEqual(report.closing_balance, 950_000)

    def test_report_for_an_account_without_transactions(self):
        report = build_report("monthly", date(2020, 1, 1), self.account)
        self.assertEqual((report.transactions, report.closing_balance), ([], 1_000_000))


class UnitTests(SimpleTestCase):
    def test_rupiah(self):
        self.assertEqual(rupiah(1_500_000), "Rp 1.500.000")
        self.assertEqual(rupiah(-2_000), "-Rp 2.000")

    async def test_websocket_rejects_anonymous_users(self):
        communicator = WebsocketCommunicator(NotificationConsumer.as_asgi(), "/notifications/")
        communicator.scope["user"] = AnonymousUser()
        connected, _ = await communicator.connect()
        self.assertFalse(connected)
