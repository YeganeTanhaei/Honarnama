from . import views
from django.urls import path

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('404/', views.page404, name='404'),
    path('category/<str:foo>/', views.category_products, name='category_products'),
    path('categor_summary/', views.category_summary, name='category_summary'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('update_user/', views.update_user, name='update_user'),
    path('update_information/', views.update_information, name='update_information'),
    path('update_password/', views.update_password, name='update_password'),
    path('product/<int:pk>/', views.product, name='product'),
    path('search/', views.search, name='search'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
