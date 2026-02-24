from django.contrib import admin
from .models import Order,clientuser, Book, Cart, CartItem, Payment


# Register your models here.
class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_price', 'payment_method', 'status', 'transaction_id', 'created_at')
    list_filter = ('status', 'payment_method')
    search_fields = ('user__name', 'transaction_id')
    actions = ['mark_as_delivered']

    def mark_as_delivered(self, request, queryset):
        queryset.update(status='Delivered')
    mark_as_delivered.short_description = "Mark selected orders as Delivered"

admin.site.register(Order, OrderAdmin)


@admin.register(clientuser)
class ClientUserAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone")  
    search_fields = ("name", "email")  


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "authar", "price", "date")
    search_fields = ("title", "authar")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("cart", "book", "quantity")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("transaction_id", "user", "amount", "status", "date")
    list_filter = ("status",)


 
