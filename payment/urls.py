from django.urls import path
from . import views

urlpatterns = [
    path('payment_success/', views.payment_success, name='payment_success'),
    path('checkout /', views.checkout, name='checkout'),
    path('billing_information/', views.billing_information, name='billing_information'),
    path('process_order/', views.process_order, name='process_order'),
    path('shipped_dashboard/', views.shipped_dashboard, name='shipped_dashboard'),
    path('unshipped_dashboard/', views.unshipped_dashboard, name='unshipped_dashboard'),
    path('order/<int:pk>/',views.orders,name='orders')
]
