from django import forms
from .models import ShippingAddress


class ShippingForm(forms.ModelForm):
    shipping_name = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'نام و نام خانوادگی'}), required=True)
    shipping_email = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'ایمیل'}), required=False)
    shipping_city = forms.CharField(label="",
                                    widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'استان'}),
                                    required=True)
    shipping_county = forms.CharField(label="",
                                      widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شهر'}),
                                      required=True)
    shipping_postal_code = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'کد پستی'}), required=True)
    shipping_address = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'آدرس'}), required=True)

    class Meta:
        model = ShippingAddress
        fields = ['shipping_name', 'shipping_city',
                  'shipping_county', 'shipping_postal_code', 'shipping_address', 'shipping_email']

        exclude = ['user', ]


#
class PaymentForm(forms.Form):
    card_number = forms.CharField(label="",
                                  widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شماره کارت'}),
                                  required=True)
    card_exp_date = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'تاریخ انقضا'}), required=True)
    card_cvv_number = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'CVV'}), required=True)
    card_address = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'آدرس صورتحساب'}), required=True)
    card_city = forms.CharField(label="",
                                widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'استان صورتحساب'}),
                                required=True)
    card_county = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'شهر صورتحساب'}), required=True)
    card__postal_code = forms.CharField(label="", widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'کد پستی صورتحساب'}), required=True)
