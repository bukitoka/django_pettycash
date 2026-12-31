from django.conf import settings
from django.core.files.storage import storages
from django.core.management.base import BaseCommand
from storages.backends.s3 import S3Storage


class Command(BaseCommand):
    help = "Create the S3 bucket for uploads if it does not exist."

    def handle(self, *args, **options):
        storage = storages["default"]
        if not isinstance(storage, S3Storage):
            self.stdout.write("S3_BUCKET is not set; using the local filesystem.")
            return
        client = storage.connection.meta.client
        existing = [bucket["Name"] for bucket in client.list_buckets()["Buckets"]]
        if settings.S3_BUCKET in existing:
            self.stdout.write(f"Bucket {settings.S3_BUCKET!r} already exists.")
            return
        client.create_bucket(Bucket=settings.S3_BUCKET)
        self.stdout.write(self.style.SUCCESS(f"Created bucket {settings.S3_BUCKET!r}."))
