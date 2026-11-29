from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Product

from .models import CartItem


@login_required
def cart_detail(request):
    items = request.user.cart_items.select_related("product")
    total = sum(i.subtotal for i in items)
    return render(request, "cart/cart.html", {"items": items, "total": total})


@login_required
@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if not product.in_stock:
        messages.error(request, "Sorry, this product is out of stock.")
        return redirect(product)
    item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.quantity = min(item.quantity + 1, product.stock)
        item.save()
    messages.success(request, f"Added '{product.name}' to your cart.")
    if request.POST.get("buy_now"):
        return redirect("checkout")
    return redirect(request.POST.get("next") or "cart_detail")


@login_required
@require_POST
def cart_update(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    try:
        qty = int(request.POST.get("quantity", 1))
    except ValueError:
        qty = 1
    if qty <= 0:
        item.delete()
    else:
        item.quantity = min(qty, item.product.stock)
        item.save()
    return redirect("cart_detail")


@login_required
@require_POST
def cart_remove(request, item_id):
    get_object_or_404(CartItem, pk=item_id, user=request.user).delete()
    messages.info(request, "Item removed from cart.")
    return redirect("cart_detail")
