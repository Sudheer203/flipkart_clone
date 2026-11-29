from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import Profile
from orders.models import OrderItem

from . import search
from .forms import ProductForm
from .models import Category, Product


def seller_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        profile = getattr(request.user, "profile", None)
        if not (profile and profile.role == Profile.SELLER):
            return HttpResponseForbidden("Seller account required.")
        return view(request, *args, **kwargs)

    return wrapper


def home(request):
    context = {
        "latest": Product.objects.filter(is_active=True).select_related("category")[:8],
        "deals": [p for p in Product.objects.filter(is_active=True) if p.discount_percent >= 20][:8],
    }
    return render(request, "catalog/home.html", context)


def product_list(request):
    q = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "")
    sort = request.GET.get("sort", "")

    if q:
        results = search.search_products(q)
        if category_slug:
            results = [p for p in results if p.category.slug == category_slug]
        if sort == "price_asc":
            results = sorted(results, key=lambda p: p.price)
        elif sort == "price_desc":
            results = sorted(results, key=lambda p: p.price, reverse=True)
    else:
        results = Product.objects.filter(is_active=True).select_related("category")
        if category_slug:
            results = results.filter(category__slug=category_slug)
        results = results.order_by({"price_asc": "price", "price_desc": "-price"}.get(sort, "-created_at"))

    page = Paginator(results, 12).get_page(request.GET.get("page"))
    return render(
        request,
        "catalog/product_list.html",
        {"page": page, "q": q, "active_category": category_slug, "sort": sort},
    )


def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("category", "seller"), pk=pk, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=pk)[:4]
    return render(request, "catalog/product_detail.html", {"product": product, "related": related})


# ---------------- Seller panel ----------------
@seller_required
def seller_dashboard(request):
    products = Product.objects.filter(seller=request.user).select_related("category")
    items = OrderItem.objects.filter(seller=request.user)
    stats = {
        "products": products.count(),
        "orders": items.count(),
        "revenue": items.exclude(status=OrderItem.CANCELLED).aggregate(t=Sum("line_total"))["t"] or 0,
        "pending": items.filter(status=OrderItem.PLACED).count(),
    }
    return render(request, "catalog/seller_dashboard.html", {"products": products, "stats": stats})


@seller_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.seller = request.user
        product.save()
        messages.success(request, "Product added.")
        return redirect("seller_dashboard")
    return render(request, "catalog/product_form.html", {"form": form, "title": "Add product"})


@seller_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("seller_dashboard")
    return render(request, "catalog/product_form.html", {"form": form, "title": "Edit product"})


@seller_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("seller_dashboard")
    return render(request, "catalog/product_confirm_delete.html", {"product": product})
