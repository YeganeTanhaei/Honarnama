import datetime
from django.db import models
from django.core.exceptions import ValidationError
from django.shortcuts import reverse
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.auth.models import User
from django.db.models.signals import post_save


# customer profile
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='کاربر')
    date_modified = models.DateField(User, auto_now=True)
    phone = models.CharField(max_length=11, verbose_name='شماره تماس')
    city = models.CharField(max_length=100, verbose_name='استان')
    county = models.CharField(max_length=100, verbose_name='شهرستان')
    postal_code = models.CharField(max_length=50, null=True, blank=True, verbose_name='کد پستی')
    address = models.CharField(max_length=400, null=True, blank=True, verbose_name='آدرس')
    old_cart = models.CharField(max_length=200, null=True, blank=True, verbose_name='سفارش گذشته')

    def __str__(self):
        return self.user.username

    class Meta:
        verbose_name = 'پروفایل'
        verbose_name_plural = 'پورفایل ها'


# creat a user profile by default when user signs up
def creat_profile(sender, instance, created, **kwargs):
    if created:
        user_profile = Profile(user=instance)
        user_profile.save()


# automate the profile things
post_save.connect(creat_profile, sender=User)


# customers
class Customer(models.Model):
    first_name = models.CharField(max_length=50, verbose_name='نام ')
    last_name = models.CharField(max_length=50, verbose_name='نام خانوادگی')
    phone_number = models.CharField(max_length=11, verbose_name='شماره تماس')
    email = models.EmailField(max_length=100, verbose_name='ایمیل')
    password = models.CharField(max_length=100, verbose_name='رمز')

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

    class Meta:
        verbose_name = 'مشتری'
        verbose_name_plural = 'مشتریان'


# category of products
class Category(models.Model):
    image = models.ImageField(upload_to='products_images/%Y/%m/%d/', verbose_name='عکس اصلی', default='default.jpg')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subs',
                               verbose_name='نام دسته اصلی')
    name = models.CharField(max_length=100, verbose_name='نام دسته')

    def __str__(self):
        return f'{self.name}'

    # @daverobb2011
    class Meta:
        verbose_name = 'دسته'
        verbose_name_plural = 'دسته ها'


# customer orders
class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name='مشتری')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, default=1, verbose_name='دسته')
    quantity = models.IntegerField(default=1, verbose_name='تعداد')
    phone_number = models.CharField(max_length=11, default='', verbose_name='شماره تماس')
    address = models.CharField(max_length=300, default='', verbose_name='آدرس')
    date = models.DateField(default=datetime.datetime.today, verbose_name='تاریخ و ساعت')
    status = models.BooleanField(default=False, verbose_name='وضعیت سفارش')

    def __str__(self):
        lines = [f"{item.content_object} (تعداد: {item.quantity})" for item in self.items.all()]
        return f'سفارش {self.customer} - {self.date}\n' + "\n".join(lines)

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارشات'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='سفارش')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)  # نوع مدل محصول (Banner, Poster, ...)
    object_id = models.PositiveIntegerField()  # ID شیء از مدل مربوطه
    content_object = GenericForeignKey('content_type', 'object_id')  # شیء محصول (مثلاً یک بنر خاص)

    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")

    def __str__(self):
        return f"{self.content_object} (x{self.quantity})"


class Meta:
    verbose_name = 'سفارش'
    verbose_name_plural = 'سفارش ها'


class Image(models.Model):
    title_photo = models.CharField(max_length=250, null=True, blank=True, verbose_name='عنوان عکس')
    image = models.ImageField(upload_to='products_images/%Y/%m/%d/')

    def __str__(self):
        return f'{self.title_photo}'

    class Meta:
        verbose_name = 'بارگذاری عکس'
        verbose_name_plural = 'بارگذاری عکس ها'


class Product(models.Model):
    img = models.ManyToManyField(Image, verbose_name='عکس')
    name = models.CharField(max_length=100, verbose_name='نام محصول')
    main_category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='main_products',
                                      limit_choices_to={'parent__isnull': True}, null=True, blank=True,
                                      verbose_name='دسته اصلی')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, default=1, null=True, blank=True,
                                 verbose_name='زیر دسته')
    # custom_width = models.PositiveIntegerField(null=True, blank=True, verbose_name='عرض دلخواه (cm)')
    # custom_height = models.PositiveIntegerField(null=True, blank=True, verbose_name='طول دلخواه (cm)')
    description = models.CharField(max_length=500, null=True, blank=True, verbose_name='توضیحات کاربر')
    description_admin = models.CharField(max_length=5000, null=True, blank=True, verbose_name='توضیحات محصول')
    price = models.PositiveIntegerField(default=0, verbose_name='قیمت')
    # Add sale
    is_sale = models.BooleanField(default=False, verbose_name='آیا در تخفیف است؟')
    sale_price = models.PositiveIntegerField(default=0, verbose_name='قیمت پس از تخفیف')

    # فیلدهای جدید برای مدیریت موجودی
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name='تعداد موجود در انبار')
    is_infinite_stock = models.BooleanField(default=False, verbose_name='موجودی بی‌نهایت')

    def is_available(self):
        """بررسی اینکه آیا محصول موجود است"""
        return self.is_infinite_stock or self.stock_quantity > 0

    def get_available_quantity(self):
        """دریافت تعداد قابل سفارش"""
        if self.is_infinite_stock:
            return 1000000  # یا هر عدد بالایی که منطقی باشد
        return self.stock_quantity

    def __str__(self):
        return f'{self.name}'

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'


class ContactUs(models.Model):
    name = models.CharField(max_length=100, verbose_name='نام ')
    email = models.EmailField(max_length=200, verbose_name='ایمیل')
    title = models.CharField(max_length=300, verbose_name='عنوان')
    message = models.TextField(verbose_name='متن')

    def __str__(self):
        return f'{self.name}'

    class Meta:
        verbose_name = 'تماس با ما'
        verbose_name_plural = 'تماس های با ما'


class Brand(models.Model):
    title = models.CharField(max_length=100, verbose_name="نام برند")
    image = models.ImageField(upload_to='brands/%Y/%m/%d/', verbose_name="لوگو")
    link = models.URLField(blank=True, null=True, verbose_name="لینک (اختیاری)")

    class Meta:
        verbose_name = "برند"
        verbose_name_plural = "برندها"

    def __str__(self):
        return self.title


class TeamMember(models.Model):
    full_name = models.CharField(max_length=150, verbose_name="نام کامل")
    designation = models.CharField(max_length=100, verbose_name="سمت/شغل")
    image = models.ImageField(upload_to='team_member/%Y/%m/%d/', verbose_name="تصویر")
    whatsapp_url = models.URLField(blank=True, null=True, verbose_name="لینک واتساپ")
    telegram_url = models.URLField(blank=True, null=True, verbose_name="لینک تلگرام")
    instagram_url = models.URLField(blank=True, null=True, verbose_name="لینک اینستاگرام")

    class Meta:
        verbose_name = "عضو تیم"
        verbose_name_plural = "اعضای تیم"

    def __str__(self):
        return self.full_name
