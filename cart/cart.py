# from mainpage.models import Product, Profile
#
#
# class Cart():
#     def __init__(self, request):
#         self.session = request.session
#         # get request
#         self.request = request
#         # get the current session key if it exists
#         cart = self.session.get('session_key')
#
#         # if the user is new so there is no session key,  Create one
#         if 'session_key' not in request.session:
#             cart = self.session['session_key'] = {}
#
#         # make sure cart is available on all pages of site
#         self.cart = cart
#
#     def add(self, product, quantity):
#         product_id = str(product.id)
#         product_qty = int(quantity)
#
#         # بررسی موجودی محصول
#         if not product.is_available():
#             return {'success': False, 'message': 'این محصول در حال حاضر ناموجود است.'}
#
#         # بررسی اینکه آیا تعداد درخواستی بیشتر از موجودی است
#         if not product.is_infinite_stock:
#             current_qty_in_cart = self.cart.get(product_id, 0)
#             total_requested = current_qty_in_cart + product_qty
#
#             if total_requested > product.stock_quantity:
#                 available_qty = product.stock_quantity - current_qty_in_cart
#                 if available_qty <= 0:
#                     return {'success': False,
#                             'message': f'شما قبلاً {current_qty_in_cart} عدد از این محصول در سبد خرید دارید. موجودی بیشتر وجود ندارد.'}
#                 else:
#                     return {'success': False,
#                             'message': f'فقط {available_qty} عدد دیگر از این محصول در انبار موجود است.'}
#
#         # logic
#         if product_id in self.cart:
#             self.cart[product_id] += product_qty
#         else:
#             self.cart[product_id] = product_qty
#
#         self.session.modified = True
#
#         # for logged in user
#         if self.request.user.is_authenticated:
#             # Get the current user profile
#             current_user = Profile.objects.filter(user__id=self.request.user.id)
#
#             # Converting
#             carty = str(self.cart)
#             carty = carty.replace("\'", "\"")
#
#             # Save carty to the Profile Model
#             current_user.update(old_cart=str(carty))
#
#         return {'success': True}
#
#     def db_add(self, product, quantity):
#         product_id = str(product)
#         product_qty = int(quantity)
#
#         # دریافت شیء محصول برای بررسی موجودی
#         try:
#             product_obj = Product.objects.get(id=int(product))
#         except Product.DoesNotExist:
#             return
#
#         # بررسی موجودی
#         if not product_obj.is_available():
#             return
#
#         if not product_obj.is_infinite_stock:
#             current_qty_in_cart = self.cart.get(product_id, 0)
#             total_requested = current_qty_in_cart + product_qty
#
#             if total_requested > product_obj.stock_quantity:
#                 available_qty = product_obj.stock_quantity - current_qty_in_cart
#                 if available_qty > 0:
#                     product_qty = available_qty
#                 else:
#                     return
#
#         if product_id in self.cart:
#             self.cart[product_id] += product_qty
#         else:
#             self.cart[product_id] = product_qty
#
#         self.session.modified = True
#
#     def cart_total(self):
#         # get product IDS
#         product_ids = self.cart.keys()
#         # lookup those keys in our products database model
#         products = Product.objects.filter(id__in=product_ids)
#         # get quantities
#         quantities = self.cart
#         # start counting at 0
#         total = 0
#
#         for key, value in quantities.items():
#             # convert key string into so we can do math
#             key = int(key)
#             for product in products:
#                 if product.id == key:
#                     if product.is_sale:
#                         total = total + (product.sale_price * value)
#                     else:
#                         total = total + (product.price * value)
#
#         return total
#
#     def __len__(self):
#         return sum(self.cart.values()) if self.cart else 0
#
#     def get_prods(self):
#         product_ids = self.cart.keys()
#         products = Product.objects.filter(id__in=product_ids)
#
#         for product in products:
#             qty = self.cart.get(str(product.id))
#
#             if product.is_sale:
#                 product.item_total = product.sale_price * qty
#             else:
#                 product.item_total = product.price * qty
#
#         return products
#
#     def get_quants(self):
#         quantities = self.cart
#         return quantities
#
#     def delete(self, product):
#         product_id = str(product)
#         # delete from dictionary/cart
#         if product_id in self.cart:
#             del self.cart[product_id]
#         self.session.modified = True
#
#         # for logged in user
#         if self.request.user.is_authenticated:
#             # get the current user profile
#             current_user = Profile.objects.filter(user__id=self.request.user.id)
#
#             # converting
#             carty = str(self.cart)
#             carty = carty.replace("\'", "\"")
#
#             # save carty to the Profile Model
#             current_user.update(old_cart=str(carty))
from mainpage.models import Product, Profile


class Cart():
    def __init__(self, request):
        self.session = request.session
        self.request = request
        cart = self.session.get('session_key')

        if 'session_key' not in request.session:
            cart = self.session['session_key'] = {}
        else:
            # تبدیل ساختار قدیمی به جدید
            converted_cart = {}
            for key, value in cart.items():
                if isinstance(value, (int, str)):
                    # ساختار قدیمی: تبدیل به جدید
                    converted_cart[key] = {
                        'quantity': int(value),
                        'user_description': ''
                    }
                else:
                    # ساختار جدید: همانطور باقی بماند
                    converted_cart[key] = value
            cart = self.session['session_key'] = converted_cart

        self.cart = cart

    def add(self, product, quantity, user_description=''):
        product_id = str(product.id)
        product_qty = int(quantity)

        # بررسی موجودی
        if not product.is_available():
            return {'success': False, 'message': 'این محصول در حال حاضر ناموجود است.'}

        # بررسی اینکه آیا تعداد درخواستی بیشتر از موجودی است
        if not product.is_infinite_stock:
            current_qty = self.cart.get(product_id, {}).get('quantity', 0)
            total_requested = current_qty + product_qty

            if total_requested > product.stock_quantity:
                available_qty = product.stock_quantity - current_qty
                if available_qty <= 0:
                    return {'success': False,
                            'message': f'شما قبلاً {current_qty} عدد از این محصول در سبد خرید دارید. موجودی بیشتر وجود ندارد.'}
                else:
                    return {'success': False,
                            'message': f'فقط {available_qty} عدد دیگر از این محصول در انبار موجود است.'}

        # ذخیره با ساختار جدید (دیکشنری)
        if product_id in self.cart:
            self.cart[product_id]['quantity'] += product_qty
            # اگر توضیحات جدید داده شده، جایگزین کن
            if user_description:
                self.cart[product_id]['user_description'] = user_description
        else:
            self.cart[product_id] = {
                'quantity': product_qty,
                'user_description': user_description
            }

        self.session.modified = True

        # برای کاربر لاگین شده
        if self.request.user.is_authenticated:
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            carty = str(self.cart)
            carty = carty.replace("\'", "\"")
            current_user.update(old_cart=str(carty))

        return {'success': True}

    def db_add(self, product, quantity):
        product_id = str(product)
        product_qty = int(quantity)

        # دریافت شیء محصول برای بررسی موجودی
        try:
            product_obj = Product.objects.get(id=int(product))
            if not product_obj.is_available():
                return

            if not product_obj.is_infinite_stock:
                current_qty = self.cart.get(product_id, {}).get('quantity', 0)
                total_requested = current_qty + product_qty

                if total_requested > product_obj.stock_quantity:
                    available_qty = product_obj.stock_quantity - current_qty
                    if available_qty > 0:
                        product_qty = available_qty
                    else:
                        return
        except Product.DoesNotExist:
            return

        if product_id in self.cart:
            self.cart[product_id]['quantity'] += product_qty
        else:
            self.cart[product_id] = {
                'quantity': product_qty,
                'user_description': ''
            }

        self.session.modified = True

    def cart_total(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        quantities = self.cart
        total = 0

        for key, value in quantities.items():
            key = int(key)
            qty = value.get('quantity', 0) if isinstance(value, dict) else int(value)

            for product in products:
                if product.id == key:
                    if product.is_sale:
                        total = total + (product.sale_price * qty)
                    else:
                        total = total + (product.price * qty)

        return total

    def __len__(self):
        total = 0
        for item in self.cart.values():
            total += item.get('quantity', 0) if isinstance(item, dict) else int(item)
        return total

    def get_prods(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)

        for product in products:
            item_data = self.cart.get(str(product.id), {})
            if isinstance(item_data, dict):
                qty = item_data.get('quantity', 0)
                product.user_description = item_data.get('user_description', '')
            else:
                qty = int(item_data)
                product.user_description = ''

            product.cart_quantity = qty

            if product.is_sale:
                product.item_total = product.sale_price * qty
            else:
                product.item_total = product.price * qty

        return products

    def get_quants(self):
        quantities = {}
        for key, value in self.cart.items():
            quantities[key] = value.get('quantity', 0) if isinstance(value, dict) else int(value)
        return quantities

    def get_item_descriptions(self):
        """دریافت توضیحات کاربر برای هر محصول"""
        descriptions = {}
        for key, value in self.cart.items():
            descriptions[key] = value.get('user_description', '') if isinstance(value, dict) else ''
        return descriptions

    def delete(self, product):
        product_id = str(product)
        if product_id in self.cart:
            del self.cart[product_id]
        self.session.modified = True

        if self.request.user.is_authenticated:
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            carty = str(self.cart)
            carty = carty.replace("\'", "\"")
            current_user.update(old_cart=str(carty))

    def update_quantity(self, product, quantity):
        """به‌روزرسانی تعداد محصول در سبد خرید"""
        product_id = str(product.id)
        quantity = int(quantity)

        if quantity <= 0:
            self.delete(product)
            return {'success': True}

        # بررسی موجودی
        if not product.is_available():
            return {'success': False, 'message': 'این محصول ناموجود است.'}

        if not product.is_infinite_stock and quantity > product.stock_quantity:
            return {'success': False, 'message': f'حداکثر {product.stock_quantity} عدد قابل سفارش است.'}

        # حفظ توضیحات قبلی
        old_description = self.cart.get(product_id, {}).get('user_description', '')

        self.cart[product_id] = {
            'quantity': quantity,
            'user_description': old_description
        }
        self.session.modified = True

        if self.request.user.is_authenticated:
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            carty = str(self.cart).replace("\'", "\"")
            current_user.update(old_cart=str(carty))

        return {'success': True}

    def update_description(self, product, description):
        """به‌روزرسانی توضیحات محصول در سبد خرید"""
        product_id = str(product.id)

        if product_id in self.cart:
            old_qty = self.cart[product_id].get('quantity', 0)
            self.cart[product_id] = {
                'quantity': old_qty,
                'user_description': description
            }

            self.session.modified = True

            if self.request.user.is_authenticated:
                current_user = Profile.objects.filter(user__id=self.request.user.id)
                carty = str(self.cart).replace("\'", "\"")
                current_user.update(old_cart=str(carty))

            return {'success': True}

        return {'success': False, 'message': 'محصول در سبد خرید یافت نشد'}

    def get_item_descriptions(self):
        """دریافت توضیحات کاربر برای هر محصول"""
        descriptions = {}
        for key, value in self.cart.items():
            if isinstance(value, dict):
                descriptions[key] = value.get('user_description', '')
            else:
                descriptions[key] = ''
        return descriptions