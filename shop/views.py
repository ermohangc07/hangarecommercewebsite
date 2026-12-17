import json
from urllib.parse import urlencode

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET

from .cart import parse_cart, price_cart
from .forms import CheckoutForm, ContactForm, TrackerForm
from .models import OrderUpdate, Orders, Product

SORT_OPTIONS = {
    "newest": ("Newest", ["-publish_date", "-id"]),
    "price-asc": ("Price: low to high", ["price", "id"]),
    "price-desc": ("Price: high to low", ["-price", "id"]),
    "name": ("Name", ["product_name", "id"]),
}
PAGE_SIZE = 12


def _categories():
    return (
        Product.objects.exclude(category__isnull=True)
        .exclude(category="")
        .values("category")
        .annotate(count=Count("id"))
        .order_by("category")
    )


def home(request):
    """Landing page: 3D hero, categories and the newest products."""
    context = {
        "featured": Product.objects.all()[:8],
        "categories": _categories()[:4],
    }
    return render(request, "shop/home.html", context)


def index(request):
    """Catalog with search, category filter, sorting and pagination."""
    query = request.GET.get("q", request.GET.get("search", "")).strip()
    category = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "newest")
    if sort not in SORT_OPTIONS:
        sort = "newest"

    products = Product.objects.all()
    if query:
        products = products.filter(
            Q(product_name__icontains=query)
            | Q(category__icontains=query)
            | Q(sub_category__icontains=query)
            | Q(description__icontains=query)
        )
    if category:
        products = products.filter(category=category)
    products = products.order_by(*SORT_OPTIONS[sort][1])

    page = Paginator(products, PAGE_SIZE).get_page(request.GET.get("page"))
    context = {
        "page": page,
        "products": page.object_list,
        "query": query,
        "active_category": category,
        "sort": sort,
        "sort_options": [(key, label) for key, (label, _) in SORT_OPTIONS.items()],
        "categories": _categories(),
        "total": page.paginator.count,
    }
    return render(request, "shop/catalog.html", context)


def search(request):
    """Old search URL, kept so existing links and bookmarks keep working."""
    query = request.GET.get("search", request.GET.get("q", "")).strip()
    url = reverse("shop:index")
    return redirect(f"{url}?{urlencode({'q': query})}" if query else url)


def all_products(request):
    return redirect("shop:index")


def productview(request, myid):
    product = get_object_or_404(Product, pk=myid)
    related = Product.objects.exclude(pk=product.pk)
    if product.category:
        related = related.filter(category=product.category)
    return render(
        request,
        "shop/product.html",
        {"product": product, "related": related[:4]},
    )


def about(request):
    return render(request, "shop/about.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks for reaching out. We'll get back to you within a day.")
            return redirect("shop:contact")
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})


def tracker(request):
    form = TrackerForm(request.POST or None)
    order = None
    updates = None
    searched = False
    if request.method == "POST" and form.is_valid():
        searched = True
        order = Orders.objects.filter(
            order_id=form.cleaned_data["order_id"],
            email__iexact=form.cleaned_data["email"],
        ).first()
        if order:
            updates = OrderUpdate.objects.filter(order_id=order.order_id)
    return render(
        request,
        "shop/tracker.html",
        {"form": form, "order": order, "updates": updates, "searched": searched},
    )


@require_GET
def cart_api(request):
    """Price a cart. ``?items={"3": 2}`` returns lines and totals as JSON."""
    cart = parse_cart(request.GET.get("items", "{}"))
    return JsonResponse(price_cart(cart).as_dict())


def checkout(request):
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            priced = price_cart(parse_cart(form.cleaned_data["items_json"]))
            if priced.is_empty:
                form.add_error(None, "Your bag is empty. Add a product before checking out.")
            else:
                data = form.cleaned_data
                address = " ".join(
                    part for part in (data["address1"], data["address2"]) if part
                )
                with transaction.atomic():
                    order = Orders.objects.create(
                        items_json=json.dumps(priced.as_dict()["lines"]),
                        amount=priced.total,
                        name=data["name"],
                        email=data["email"],
                        address=address,
                        city=data["city"],
                        state=data["state"],
                        zip_code=data["zip_code"],
                        phone=data["phone"],
                    )
                    OrderUpdate.objects.create(
                        order_id=order.order_id, update_desc="The order has been placed"
                    )
                placed = request.session.get("placed_orders", [])
                request.session["placed_orders"] = (placed + [order.order_id])[-20:]
                return redirect("shop:checkout_success", order_id=order.order_id)
    else:
        initial = {}
        if request.user.is_authenticated:
            user = request.user
            initial = {"email": user.email, "name": user.get_full_name()}
        form = CheckoutForm(initial=initial)
    return render(request, "shop/checkout.html", {"form": form})


def checkout_success(request, order_id):
    # Only the browser that placed the order can see its confirmation page.
    if order_id not in request.session.get("placed_orders", []):
        raise Http404
    order = get_object_or_404(Orders, order_id=order_id)
    try:
        lines = json.loads(order.items_json)
    except ValueError:
        lines = []
    return render(request, "shop/checkout_success.html", {"order": order, "lines": lines})
