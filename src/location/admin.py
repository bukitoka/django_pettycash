from django.contrib import admin

from .models import Location


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("site", "city", "area", "address")
    search_fields = ("site", "city", "area")
