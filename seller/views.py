from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Product
from orders.models import OrderItem


@login_required
def seller_dashboard(request):
    products = Product.objects.filter(seller=request.user)

    order_items = (
        OrderItem.objects
        .filter(seller=request.user)
        .select_related("order", "product")
        .order_by("-order__created_at")
    )

    context = {
        "products": products,
        "order_items": order_items,
        "total_products": products.count(),
        "total_orders": order_items.count(),
        "placed_orders": order_items.filter(
            status=OrderItem.PLACED
        ).count(),
        "shipped_orders": order_items.filter(
            status=OrderItem.SHIPPED
        ).count(),
        "delivered_orders": order_items.filter(
            status=OrderItem.DELIVERED
        ).count(),
    }

    return render(request, "seller/dashboard.html", context)


@login_required
@require_POST
def update_order_status(request, item_id):
    item = get_object_or_404(
        OrderItem,
        pk=item_id,
        seller=request.user
    )

    new_status = request.POST.get("status")

    valid_transition = (
        (item.status == OrderItem.PLACED
         and new_status == OrderItem.SHIPPED)
        or
        (item.status == OrderItem.SHIPPED
         and new_status == OrderItem.DELIVERED)
    )

    if valid_transition:
        item.status = new_status
        item.save(update_fields=["status"])
        messages.success(request, "Order status updated successfully.")
    else:
        messages.error(request, "Invalid order status update.")

    return redirect("seller_dashboard")