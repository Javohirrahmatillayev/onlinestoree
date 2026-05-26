from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product_name', 'price', 'quantity', 'subtotal')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'status', 'total_price', 'paid', 'created_at')
    list_filter = ('status', 'paid', 'created_at')
    search_fields = ('full_name', 'email')
    list_editable = ('status',)
    readonly_fields = ('created_at', 'updated_at', 'paid_at')
    inlines = [OrderItemInline]

