from django.contrib import admin
from .models import ShippingAddress, Order, OrderItem
from django.contrib.auth.models import User

admin.site.register(ShippingAddress)
admin.site.register(Order)
admin.site.register(OrderItem)


# creating OrderItem inline
class OrderItemInline(admin.StackedInline):
    model = OrderItem
    extra = 0


# extending Order model
class OrderAdmin(admin.ModelAdmin):
    model = Order
    readonly_fields = ["date_ordered"]
    inlines = [OrderItemInline]


# unregister Order model
admin.site.unregister(Order)

# re-register our Order and OrderAdmin model
admin.site.register(Order, OrderAdmin)
