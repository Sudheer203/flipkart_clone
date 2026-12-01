from django.urls import path
from . import views

urlpatterns = [
    path("", views.seller_dashboard, name="seller_dashboard"),
    path(
        "orders/<int:item_id>/update-status/",
        views.update_order_status,
        name="update_order_status"
    ),
]