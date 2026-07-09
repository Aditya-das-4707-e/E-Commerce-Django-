from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'full_name', 'total', 'status', 'created']
    list_filter = ['status', 'created']
    list_editable = ['status']
    search_fields = ['full_name', 'email', 'user__username']
    inlines = [OrderItemInline]
