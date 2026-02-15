import datetime
import pytz
from django.db import models
from django.utils import timezone
from mainpage.models import Product
from django.db.models.signals import post_save, pre_save
from django.contrib.auth.models import User
from django.dispatch import receiver


class ShippingAddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, verbose_name='کاربر')
    shipping_name = models.CharField(max_length=120, verbose_name='نام و نام خانوادگی')
    shipping_email = models.CharField(max_length=200, verbose_name='ایمیل')
    shipping_city = models.CharField(max_length=100, verbose_name='استان')
    shipping_county = models.CharField(max_length=100, verbose_name='شهر')
    shipping_postal_code = models.CharField(max_length=50, null=True, blank=True, verbose_name='کد پستی')
    shipping_address = models.CharField(max_length=400, verbose_name='آدرس')

    def __str__(self):
        return f'نشانی محل تحویل {str(self.id)} '

    class Meta:
        verbose_name = ' نشانی تحویل کالا'
        verbose_name_plural = ' نشانی های تحویل کالا'


# creat a user shipping address by default when user signs up
def creat_shipping_address(sender, instance, created, **kwargs):
    if created:
        user_shipping_address = ShippingAddress(user=instance)
        user_shipping_address.save()


# automate the profile things
post_save.connect(creat_shipping_address, sender=User)


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, verbose_name='کاربر')
    name = models.CharField(max_length=120, verbose_name='نام و نام خانوادگی')
    email = models.EmailField(max_length=200, null=True, blank=True, verbose_name='ایمیل')
    shipping_address = models.TextField(max_length=20000, verbose_name='نشانی تحویل کالا')
    amount_paid = models.CharField(max_length=50, verbose_name='مبلغ پرداخت شده')
    date_ordered = models.DateTimeField(auto_now_add=True, verbose_name='زمان ثبت سفارش')
    shipped = models.BooleanField(default=False, verbose_name='تحویل داده شده')
    date_shipped = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ تحویل')

    def __str__(self):
        return f'سفارش {str(self.id)}'

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارشات'

    def get_jalali_date_ordered(self):
        """تبدیل تاریخ سفارش به شمسی با ساعت ایران"""
        if not self.date_ordered:
            return ""
        try:
            import jdatetime
            # تبدیل به timezone تهران
            tehran_tz = pytz.timezone('Asia/Tehran')
            local_time = timezone.localtime(self.date_ordered, timezone=tehran_tz)

            # تبدیل به شمسی
            jalali_date = jdatetime.datetime.fromgregorian(datetime=local_time)
            return jalali_date.strftime('%Y/%m/%d %H:%M:%S')
        except Exception:
            return str(self.date_ordered)

    def get_jalali_date_shipped(self):
        """تبدیل تاریخ ارسال به شمسی با ساعت ایران"""
        if not self.date_shipped:
            return ""
        try:
            import jdatetime
            tehran_tz = pytz.timezone('Asia/Tehran')
            local_time = timezone.localtime(self.date_shipped, timezone=tehran_tz)

            jalali_date = jdatetime.datetime.fromgregorian(datetime=local_time)
            return jalali_date.strftime('%Y/%m/%d %H:%M:%S')
        except Exception:
            return str(self.date_shipped)


# adding shipping date automatically
@receiver(pre_save, sender=Order)
def set_shipped_date_on_update(sender, instance, **kwargs):
    if instance.pk:
        now = datetime.datetime.now()
        object = sender._default_manager.get(pk=instance.pk)
        if instance.shipped and not object.shipped:
            instance.date_shipped = now


class OrderItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, verbose_name='کاربر')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, verbose_name='سفارش')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True, verbose_name='محصول')
    quantity = models.PositiveIntegerField(default=1, verbose_name='تعداد')
    price = models.CharField(max_length=50, verbose_name='قیمت')
    user_description = models.TextField(max_length=1000, null=True, blank=True, verbose_name='توضیحات مشتری')
    def __str__(self):
        return f'محصول سفارش شده{str(self.id)}'

    class Meta:
        verbose_name = 'محصول سفارش شده'
        verbose_name_plural = 'محصولات سفارش شده'