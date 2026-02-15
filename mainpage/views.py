from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Product, Profile, Brand,TeamMember
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import SignUpForm, UpdateUserForm, ChangePasswordForm, UserInformationForm, ContactUsForm
from cart.cart import Cart
from django.db.models import Q
import json
from payment.forms import ShippingForm
from payment.models import ShippingAddress
from django.core.mail import send_mail
from django.conf import settings


def dashboard(request):
    return render(request, 'basedashboard.html')


def page404(request):
    return render(request, 'mainpage/404.html')


def about(request):
    team_members = TeamMember.objects.all()
    return render(request, 'mainpage/about.html',{'team_members': team_members})


def contact(request):
    if request.method == 'POST':
        form = ContactUsForm(request.POST)
        if form.is_valid():
            # ذخیره پیام در دیتابیس (اختیاری ولی خوبه)
            contact_instance = form.save()

            # ارسال ایمیل به ادمین
            subject = f"تماس با ما: {contact_instance.title}"
            message = f"""
نام فرستنده: {contact_instance.name}
ایمیل: {contact_instance.email}
پیام:
{contact_instance.message}
            """
            from_email = contact_instance.email  # یا settings.DEFAULT_FROM_EMAIL
            recipient_list = [settings.EMAIL_HOST_USER]  # یا یک لیست از ایمیل‌های ادمین

            try:
                send_mail(
                    subject,
                    message,
                    from_email,
                    recipient_list,
                    fail_silently=False,
                )
                messages.success(request, 'پیام شما با موفقیت ارسال شد!')
            except Exception as e:
                messages.error(request, f'خطا در ارسال ایمیل: {str(e)}')

            return redirect('contact')
    else:
        form = ContactUsForm()

    return render(request, 'mainpage/contact.html', {'form': form})


def index(request):
    products = Product.objects.all()
    category = Category.objects.filter(parent__isnull=True)
    brands = Brand.objects.all()
    team_members = TeamMember.objects.all()
    return render(request, 'mainpage/index.html', {'category': category, 'products': products,'brands': brands,'team_members': team_members})

def category_summary(request):
    categories = Category.objects.filter(parent__isnull=True)
    return render(request, 'mainpage/category_summary.html', {'categories': categories})


# def category_products(request, foo):
#     # # replace hyphens with spaces
#     # foo = foo.replace('_', ' ')
#     # # grab the category from the url
#     # try:
#     #     # look up the category
#     #     category = Category.objects.get(name=foo)
#     #     products = Product.objects.filter(category=category)
#     #     return render(request, 'mainpage/category_products.html', {'category': category, 'products': products})
#     # except:
#     #     messages.success(request, 'این دسته بندی محصول وجود ندارد')
#     #     return redirect('index')

def category_products(request, foo):
    # replace hyphens with spaces
    foo = foo.replace('_', ' ')
    # ۱. پیدا کردن خودِ دسته (مثلاً بنر)
    category = get_object_or_404(Category, name=foo)

    # ۲. پیدا کردن زیرمجموعه‌های آن (مثلاً بنر فوری، بنر زیارتی)
    sub_categories = Category.objects.filter(parent=category)

    if sub_categories.exists():
        # اگر زیرمجموعه داشت، برو به صفحه انتخاب نوع بنر
        return render(request, 'mainpage/sub_category_list.html', {
            'category': category,
            'sub_categories': sub_categories
        })
    else:
        # اگر زیرمجموعه نداشت، یعنی دسته نهایی است و محصولاتش را نشان بده
        product = Product.objects.filter(category=category).first()
        return render(request, 'mainpage/product.html', {
            'category': category,
            'product': product,
        })


def login_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # shopping cart
            current_user = Profile.objects.get(user__id=request.user.id)
            # get saved cart from database
            saved_cart = current_user.old_cart
            # converting database string to python dictionary
            if saved_cart:
                # converting into dictionary by using json
                converted_cart = json.loads(saved_cart)
                # adding loaded cart dictionary to session and get the cart
                cart = Cart(request)
                # adding items from database
                for key, value in converted_cart.items():
                    cart.db_add(product=key, quantity=value)
            messages.success(request, 'شما با موفقیت به حساب کاربری خود وارد شدید')
            return redirect('index')
        else:
            messages.success(request, 'مشکلی پیش آمد, لطفا دوباره امتحان کنید')
            return redirect('login')
    else:
        return render(request, 'mainpage/login.html')


def logout_user(request):
    logout(request)
    messages.success(request, 'شما از حساب کاربری خود خارج شدید')
    return redirect('index')


def register_user(request):
    form = SignUpForm()
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            # login user
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, 'نام کاربری ایجاد شد لطفاً اطلاعات کاربری خود را وارد کنید')
            return redirect('update_information')
        else:
            messages.success(request, 'مشکلی پیش آمد لطفا دوباره وارد حساب کاربری شوید')
            return redirect('register')
    else:
        return render(request, 'mainpage/register.html', {'form': form})


def update_user(request):
    if request.user.is_authenticated:
        current_user = User.objects.get(pk=request.user.id)
        user_form = UpdateUserForm(request.POST or None, instance=current_user)
        if user_form.is_valid():
            user_form.save()
            login(request, current_user)
            messages.success(request, 'اطلاعات حساب کاربری بروزرسانی شد')
            return redirect('index')
        return render(request, 'mainpage/update_user.html', {'user_form': user_form})
    else:
        messages.success(request, 'ابتدا باید وارد حساب کاربری خود شوید تا به این صفحه دسترسی داشته باشید')
        return redirect('login')


def update_password(request):
    if request.user.is_authenticated:
        current_user = request.user
        # making sure they fill out form
        if request.method == 'POST':
            form = ChangePasswordForm(current_user, request.POST)
            # Is the form valid
            if form.is_valid():
                form.save()
                messages.success(request, "رمز عبور شما با موفقیت به‌روزرسانی شد")
                login(request, current_user)
                return redirect('update_user')
            else:
                for error in list(form.errors.values()):
                    messages.error(request, error)
                    return redirect('update_password')
        else:
            form = ChangePasswordForm(current_user)
            return render(request, 'mainpage/update_password.html', {'form': form})
    else:
        messages.success(request, 'برای مشاهده این صفحه باید وارد حساب کاربری خود شوید')
        return redirect('index')


def product(request, pk):
    product = Product.objects.get(id=pk)
    return render(request, 'mainpage/product.html', {'product': product})


def update_information(request):
    if request.user.is_authenticated:
        # Get Current User
        current_user = Profile.objects.get(user__id=request.user.id)
        # Get Current User's Shipping Info
        shipping_user = ShippingAddress.objects.get(user__id=request.user.id)

        # Get original User Form
        form = UserInformationForm(request.POST or None, instance=current_user)
        # Get User's Shipping Form
        shipping_form = ShippingForm(request.POST or None, instance=shipping_user)
        if form.is_valid() or shipping_form.is_valid():
            # Save original form
            form.save()
            # Save shipping form
            shipping_form.save()

            messages.success(request, 'اطلاعات حساب کاربری بروزرسانی شد')
            return redirect('index')
        return render(request, "mainpage/update_information.html", {'form': form, 'shipping_form': shipping_form})
    else:
        messages.success(request, 'ابتدا باید وارد حساب کاربری خود شوید تا به این صفحه دسترسی داشته باشید')
        return redirect('login')


def search(request):
    # determine if they filled out the form
    if request.method == "POST":
        searched = request.POST['searched']
        # query the products database model
        searched = Product.objects.filter(Q(name__icontains=searched) | Q(description__icontains=searched))
        #  for null occasion
        if not searched:
            messages.success(request, 'محصولی با این مشخصات وجود ندارد')
            return render(request, 'mainpage/search.html')
        return render(request, 'mainpage/search.html', {'searched': searched})
    else:
        return render(request, 'mainpage/search.html')
