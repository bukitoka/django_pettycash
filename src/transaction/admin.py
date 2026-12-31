from django.contrib import admin

from .models import PettyCashTransaction, PurchaseCategory


@admin.register(PurchaseCategory)
class PurchaseCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(PettyCashTransaction)
class PettyCashTransactionAdmin(admin.ModelAdmin):
    list_display = ("date", "type", "amount", "account", "category", "user", "location")
    list_filter = ("type", "account", "category")
    list_select_related = ("account", "category", "user", "location")
    search_fields = ("description",)
    date_hierarchy = "date"
