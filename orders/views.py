from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Product
from catalog.views import seller_required

from .forms import CheckoutForm
from .models import Order, OrderItem


@login_required
def checkout(request):
    items = list(request.user.cart_items.select_related("product"))
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("cart_detail")

    total = sum(i.subtotal for i in items)
    profile = getattr(request.user, "profile", None)
    initial = {
        "full_name": request.user.get_full_name() or request.user.username,
        "phone": getattr(profile, "phone", ""),
        "address": getattr(profile, "address", ""),
    }
    form = CheckoutForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            # lock product rows so stock can't go negative under concurrent orders
            products = {
                p.pk: p
                for p in Product.objects.select_for_update().filter(pk__in=[i.product_id for i in items])
            }
            for item in items:
                product = products[item.product_id]
                if product.stock < item.quantity or not product.is_active:
                    messages.error(request, f"'{product.name}' doesn't have enough stock. Please adjust your cart.")
                    return redirect("cart_detail")

            order = form.save(commit=False)
            order.user = request.user
            order.total = total
            order.save()
            for item in items:
                product = products[item.product_id]
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    seller=product.seller,
                    product_name=product.name,
                    price=product.price,
                    quantity=item.quantity,
                    line_total=product.price * item.quantity,
                )
                product.stock -= item.quantity
                product.save(update_fields=["stock"])
            request.user.cart_items.all().delete()
        messages.success(request, f"Order #{order.pk} placed successfully!")
        return redirect("order_detail", pk=order.pk)

    return render(request, "orders/checkout.html", {"form": form, "items": items, "total": total})


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
@require_POST
def order_cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    with transaction.atomic():
        for item in order.items.select_related("product").filter(status=OrderItem.PLACED):
            item.status = OrderItem.CANCELLED
            item.save(update_fields=["status"])
            if item.product:
                item.product.stock += item.quantity
                item.product.save(update_fields=["stock"])
    messages.info(request, "Order cancelled (items already shipped are not affected).")
    return redirect("order_detail", pk=pk)


# ---------------- Seller order management ----------------
@seller_required
def seller_orders(request):
    items = (
        OrderItem.objects.filter(seller=request.user)
        .select_related("order", "order__user")
        .order_by("-order__created_at")
    )
    return render(
        request,
        "orders/seller_orders.html",
        {"items": items, "statuses": OrderItem.STATUS_CHOICES},
    )


@seller_required
@require_POST
def seller_update_status(request, item_id):
    item = get_object_or_404(OrderItem, pk=item_id, seller=request.user)
    new_status = request.POST.get("status")
    if new_status in dict(OrderItem.STATUS_CHOICES):
        if new_status == OrderItem.CANCELLED and item.status != OrderItem.CANCELLED and item.product:
            item.product.stock += item.quantity
            item.product.save(update_fields=["stock"])
        item.status = new_status
        item.save(update_fields=["status"])
        messages.success(request, "Order status updated.")
    return redirect("seller_orders")
