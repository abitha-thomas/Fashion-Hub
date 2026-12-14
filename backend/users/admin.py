from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'full_name', 'phone', 'role', 'is_active')
    search_fields = ('email', 'full_name')
    list_filter = ('role', 'is_active')


    