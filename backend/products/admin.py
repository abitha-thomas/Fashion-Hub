
from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'category',
        'brand',
        'price',
        'stock',
        'is_active',
    )

    search_fields = ('name', 'brand')

    list_filter = ('category', 'is_active')