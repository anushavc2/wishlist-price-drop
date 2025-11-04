from django.contrib import admin
from .models import Product, WishlistItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'link')
    search_fields = ('name',)

@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_email', 'product', 'last_notified_price', 'created_at')
    search_fields = ('user_email', 'product__name')
