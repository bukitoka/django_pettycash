from django.contrib import admin

from .models import PettyCashAccount, PettyCashGroup


@admin.register(PettyCashGroup)
class PettyCashGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(PettyCashAccount)
class PettyCashAccountAdmin(admin.ModelAdmin):
    list_display = ("name", "group", "balance")
    list_filter = ("group",)
    list_select_related = ("group",)
    search_fields = ("name",)
