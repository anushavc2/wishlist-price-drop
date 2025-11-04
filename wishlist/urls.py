from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/wishlist/', views.get_wishlist, name='get_wishlist'),
    path('api/wishlist/add/', views.add_to_wishlist, name='add_to_wishlist'),
    path('api/wishlist/delete/<str:product_name>/', views.delete_wishlist_item, name='delete_wishlist_item'),
    path('api/product/update_price/', views.update_product_price, name='update_product_price'),
    path('api/notifications/consume/', views.consume_notifications, name='consume_notifications'), 
]
