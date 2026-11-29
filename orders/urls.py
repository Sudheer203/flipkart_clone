from django.urls import path

from . import views

urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("", views.order_list, name="order_list"),
    path("<int:pk>/", views.order_detail, name="order_detail"),
    path("<int:pk>/cancel/", views.order_cancel, name="order_cancel"),
    path("seller/", views.seller_orders, name="seller_orders"),
    path("seller/item/<int:item_id>/status/", views.seller_update_status, name="seller_update_status"),
]
