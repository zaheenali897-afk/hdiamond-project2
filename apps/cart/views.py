from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.products.forms import AddToCartForm
from apps.products.models import Product

from .cart import MAX_QTY, Cart


def cart_detail(request):
    return render(request, "cart/cart.html", {"cart": Cart(request)})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    form = AddToCartForm(request.POST, product=product)
    if not form.is_valid():
        for errors in form.errors.values():
            messages.error(request, errors[0])
        return redirect(product.get_absolute_url())
    variation = form.cleaned_data.get("variation")
    if variation is None and not product.in_stock:
        messages.error(request, f"Sorry, {product.name} is out of stock. Book an appointment and we'll make one for you.")
        return redirect(product.get_absolute_url())
    cart = Cart(request)
    cart.add(product, form.cleaned_data["quantity"], form.cleaned_data["colour"], form.cleaned_data["size"], variation,
             form.cleaned_data.get("stone"))
    messages.success(request, f"{product.name} was added to your bag.")
    if request.POST.get("buy_now"):
        return redirect("orders:checkout")
    return redirect("cart:detail")


@require_POST
def cart_update(request):
    cart = Cart(request)
    key = request.POST.get("key", "")
    try:
        qty = int(request.POST.get("quantity", 1))
    except ValueError:
        qty = 1
    cart.set_quantity(key, max(0, min(qty, MAX_QTY)))
    messages.success(request, "Your bag was updated.")
    return redirect("cart:detail")


@require_POST
def cart_remove(request):
    Cart(request).remove(request.POST.get("key", ""))
    messages.success(request, "Item removed from your bag.")
    return redirect("cart:detail")


@require_POST
def coupon_apply(request):
    from apps.website.models import SiteSettings

    cart = Cart(request)
    if not SiteSettings.load().show_coupon_field:
        messages.error(request, "Coupon codes are not available at the moment.")
        return redirect("cart:detail")
    error = cart.apply_coupon(request.POST.get("code", ""))
    if error:
        messages.error(request, error)
    else:
        messages.success(request, "Coupon applied.")
    return redirect("orders:checkout" if request.POST.get("next") == "checkout" else "cart:detail")


@require_POST
def coupon_remove(request):
    Cart(request).remove_coupon()
    messages.success(request, "Coupon removed.")
    return redirect("cart:detail")
