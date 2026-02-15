from django.shortcuts import render, get_object_or_404, redirect
from .cart import Cart
from mainpage.models import Product
from django.http import JsonResponse
from django.contrib import messages


def cart_summary(request):
    # Get the cart
    cart = Cart(request)
    cart_products = cart.get_prods
    quantities = cart.get_quants
    totals = cart.cart_total()
    return render(request, "cart/cart_summary.html",
                  {"cart_products": cart_products, "quantities": quantities, "totals": totals})


def cart_add(request):
    cart = Cart(request)

    if request.method == 'POST':
        product_id = int(request.POST.get('product_id'))
        product_qty = int(request.POST.get('product_qty'))
        user_description = request.POST.get('user_description', '').strip()

        product = get_object_or_404(Product, id=product_id)

        result = cart.add(
            product=product,
            quantity=product_qty,
            user_description=user_description
        )

        if result.get('success'):
            messages.success(request, 'محصول به سبد خرید اضافه شد')
        else:
            messages.error(request, result.get('message', 'خطا در افزودن به سبد خرید'))

        # ریدایرکت به همان صفحه
        return redirect(request.META.get('HTTP_REFERER', 'index'))

    return redirect('index')

def cart_delete(request):
    # get the cart
    cart = Cart(request)
    # test for POST
    if request.POST.get('action') == 'post':
        # get stuff
        product_id = int(request.POST.get('product_id'))
        # call delete function in cart
        cart.delete(product=product_id)
        response = JsonResponse({'product': product_id})
        messages.success(request, 'محصول از سبد خرید حذف شد')
        return response
