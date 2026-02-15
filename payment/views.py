from django.shortcuts import render, redirect
from cart.cart import Cart
from payment.models import ShippingAddress, Order, OrderItem
from payment.forms import ShippingForm, PaymentForm
from django.contrib import messages
from django.contrib.auth.models import User
from mainpage.models import Product, Profile
import datetime


def payment_success(request):
    return render(request, 'payment/payment_success.html')


def checkout(request):
    # get cart
    cart = Cart(request)
    cart_products = cart.get_prods
    quantities = cart.get_quants
    totals = cart.cart_total()
    if request.user.is_authenticated:
        # logged in user
        shipping_user = ShippingAddress.objects.get(user__id=request.user.id)
        # Shipping Form
        shipping_form = ShippingForm(request.POST or None, instance=shipping_user)
        return render(request, "payment/checkout.html",
                      {"cart_products": cart_products, "quantities": quantities, "totals": totals,
                       "shipping_form": shipping_form})
    else:
        # checkout as guest
        shipping_form = ShippingForm(request.POST or None)
        return render(request, "payment/checkout.html",
                      {"cart_products": cart_products, "quantities": quantities, "totals": totals,
                       "shipping_form": shipping_form})


def billing_information(request):
    if request.POST:
        # get cart
        cart = Cart(request)
        cart_products = cart.get_prods
        quantities = cart.get_quants
        totals = cart.cart_total()

        # creat a session with shipping information
        my_shipping = request.POST
        request.session['my_shipping'] = my_shipping

        # checking if user is authenticated
        if request.user.is_authenticated:
            # get billing form
            billing_form = PaymentForm()
            return render(request, "payment/billing_information.html",
                          {'cart_products': cart_products, 'quantities': quantities, 'totals': totals,
                           'shipping_information': request.POST, 'billing_form': billing_form})
        else:
            # get billing form
            billing_form = PaymentForm()
            return render(request, "payment/billing_information.html",
                          {'cart_products': cart_products, 'quantities': quantities, 'totals': totals,
                           'shipping_information': request.POST, 'billing_form': billing_form})
        shipping_form = request.POST
        return render(request, "payment/billing_information.html",
                      {'cart_products': cart_products, 'quantities': quantities, 'totals': totals,
                       'shipping_form': shipping_form})
    else:
        messages.success(request, 'شما اجازه دسترسی به این بخش را ندارید')
        return redirect('index')


def process_order(request):
    if request.POST:
        cart = Cart(request)
        cart_products = cart.get_prods
        quantities = cart.get_quants
        totals = cart.cart_total()
        descriptions = cart.get_item_descriptions()

        # ⬅️ این قسمت جدید اضافه کن (بررسی موجودی قبل از ثبت)
        for product in cart_products():
            qty = quantities().get(str(product.id), 0)
            if not product.is_infinite_stock and product.stock_quantity < qty:
                messages.error(request,
                               f'موجودی "{product.name}" کافی نیست. فقط {product.stock_quantity} عدد موجود است.')
                return redirect('cart_summary')

        my_shipping = request.session.get('my_shipping')
        name = my_shipping['shipping_name']
        email = my_shipping['shipping_email']
        shipping_address = f"{my_shipping['shipping_city']}\n{my_shipping['shipping_county']}\n{my_shipping['shipping_address']}\n{my_shipping['shipping_postal_code']}\n"
        amount_paid = totals

        if request.user.is_authenticated:
            user = request.user
            creat_order = Order(user=user, name=name, email=email, shipping_address=shipping_address,
                                amount_paid=amount_paid)
            creat_order.save()
            order_id = creat_order.pk

            for product in cart_products():
                product_id = str(product.id)
                qty = quantities().get(str(product.id), 0)  # ⬅️ این خط عوض کن

                if product.is_sale:
                    price = product.sale_price
                else:
                    price = product.price

                # ⬅️ این ۳ خط جدید اضافه کن (کاهش موجودی)
                if not product.is_infinite_stock:
                    product.stock_quantity -= qty
                    product.save()

                create_order_items = OrderItem(
                    user=user,
                    order_id=order_id,
                    product_id=product_id,
                    quantity=qty,  # ⬅️ این خط عوض کن
                    price=price,
                    user_description=descriptions.get(str(product.id), '')
                )
                create_order_items.save()

            # پاک کردن سبد خرید
            for key in list(request.session.keys()):
                if key == 'session_key':
                    del request.session[key]

            current_user = Profile.objects.filter(user__id=request.user.id)
            current_user.update(old_cart="")

            messages.success(request, 'سفارش شما ثبت گردید')
            return redirect('index')
        else:
            # برای کاربر مهمان (همین تغییرات رو اینجا هم بده)
            creat_order = Order(name=name, email=email, shipping_address=shipping_address,
                                amount_paid=amount_paid)
            creat_order.save()
            order_id = creat_order.pk

            for product in cart_products():
                product_id = str(product.id)
                qty = quantities().get(str(product.id), 0)  # ⬅️ این خط عوض کن

                if product.is_sale:
                    price = product.sale_price
                else:
                    price = product.price

                # ⬅️ این ۳ خط جدید اضافه کن
                if not product.is_infinite_stock:
                    product.stock_quantity -= qty
                    product.save()

                create_order_items = OrderItem(
                    order_id=order_id,
                    product_id=product_id,
                    quantity=qty,  # ⬅️ این خط عوض کن
                    price=price,
                    user_description=descriptions.get(str(product.id), '')
                )
                create_order_items.save()

            for key in list(request.session.keys()):
                if key == 'session_key':
                    del request.session[key]

            messages.success(request, 'سفارش شما ثبت گردید')
            return redirect('index')
    else:
        messages.success(request, 'شما اجازه دسترسی به این بخش را ندارید')
        return redirect('index')

def shipped_dashboard(request):
    if request.user.is_authenticated and request.user.is_superuser:
        orders = Order.objects.filter(shipped=True)
        if request.POST:
            status = request.POST['shipping_status']
            number = request.POST['number']
            order = Order.objects.filter(id=number)
            now = datetime.datetime.now()
            order.update(shipped=False, date_shipped=now)
            messages.success(request, 'وضعیت ارسال به‌روزرسانی شد')
            return redirect('index')
        return render(request, 'payment/shipped_dashboard.html', {'orders': orders})
    else:
        messages.success(request, 'شما اجازه دسترسی به این بخش را ندارید')
        return redirect('index')


def unshipped_dashboard(request):
    if request.user.is_authenticated and request.user.is_superuser:
        orders = Order.objects.filter(shipped=False)
        if request.POST:
            status = request.POST['shipping_status']
            number = request.POST['number']
            order = Order.objects.filter(id=number)
            now = datetime.datetime.now()
            order.update(shipped=True, date_shipped=now)
            messages.success(request, 'وضعیت ارسال به‌روزرسانی شد')
            return redirect('index')
        return render(request, 'payment/unshipped_dashboard.html', {'orders': orders})
    else:
        messages.success(request, 'شما اجازه دسترسی به این بخش را ندارید')
        return redirect('index')


def orders(request, pk):
    if request.user.is_authenticated and request.user.is_superuser:
        # getting customer order
        order = Order.objects.get(id=pk)
        # getting order items
        order_item = OrderItem.objects.filter(order=pk)

        # تبدیل تاریخ‌ها به شمسی برای نمایش در قالب
        if request.POST:
            status = request.POST['shipping_status']
            if status == 'true':
                # getting order
                order = Order.objects.filter(id=pk)
                # updating status
                order.update(shipped=True)
            else:
                # getting order
                order = Order.objects.filter(id=pk)
                # updating status
                now = datetime.datetime.now()
                order.update(shipped=False, date_shipped=now)
            messages.success(request, 'وضعیت ارسال به‌روزرسانی شد')
            return redirect('index')

        return render(request, 'payment/orders.html', {
            'order': order,
            'order_item': order_item,
        })
    else:
        messages.success(request, 'شما اجازه دسترسی به این بخش را ندارید')
        return redirect('index')