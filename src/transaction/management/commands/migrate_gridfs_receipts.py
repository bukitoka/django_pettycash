"""Copy receipts stored as MongoDB GridFS ids into the configured Django storage."""

import os
import re

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError

from transaction.models import PettyCashTransaction

OBJECT_ID = re.compile(r"^[0-9a-f]{24}$")


def extension_for(data: bytes) -> str:
    """Old uploads kept no file name, so sniff the type from the first bytes."""
    if data.startswith(b"\x89PNG"):
        return "png"
    if data.startswith(b"GIF8"):
        return "gif"
    if data.startswith(b"%PDF"):
        return "pdf"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return "jpg"


class Command(BaseCommand):
    help = "Move GridFS receipts to file storage. Needs MONGO_HOST and MONGO_DB."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Only report what would move.")

    def handle(self, *args, dry_run=False, **options):
        try:
            from bson.objectid import ObjectId
            from gridfs import GridFS
            from pymongo import MongoClient
        except ImportError as error:
            raise CommandError("Install the driver first: uv sync --group gridfs") from error

        host, database = os.environ.get("MONGO_HOST"), os.environ.get("MONGO_DB")
        if not host or not database:
            raise CommandError("Set MONGO_HOST and MONGO_DB.")

        fs = GridFS(MongoClient(host)[database])
        moved = missing = 0
        for transaction in PettyCashTransaction.objects.exclude(receipt="").exclude(receipt=None):
            file_id = transaction.receipt.name
            if not OBJECT_ID.match(file_id):
                continue  # already migrated
            if not fs.exists(ObjectId(file_id)):
                missing += 1
                self.stderr.write(f"{transaction.pk}: GridFS file {file_id} not found")
                continue
            moved += 1
            if dry_run:
                continue
            data = fs.get(ObjectId(file_id)).read()
            transaction.receipt.save(f"{file_id}.{extension_for(data)}", ContentFile(data))

        verb = "Would move" if dry_run else "Moved"
        self.stdout.write(self.style.SUCCESS(f"{verb} {moved} receipt(s); {missing} missing."))
