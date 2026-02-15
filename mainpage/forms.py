from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, SetPasswordForm
from django import forms
from .models import Profile
from .models import ContactUs


class UpdateUserForm(UserChangeForm):
    # Hide Password stuff
    password = None
    # Get other fields
    email = forms.EmailField(label="",
                             widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'آدرس ایمیل'}),
                             required=False)
    first_name = forms.CharField(label="", max_length=100,
                                 widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام'}),
                                 required=False)
    last_name = forms.CharField(label="", max_length=100,
                                widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام خانوادگی'}),
                                required=False)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        super(UpdateUserForm, self).__init__(*args, **kwargs)

        self.fields['username'].widget.attrs['class'] = 'form-control'
        self.fields['username'].widget.attrs['placeholder'] = 'User Name'
        self.fields['username'].label = ''
        self.fields[
            'username'].help_text = '<span class="form-text text-muted"><small>حداکثر ۱۵۰ کاراکتر. فقط حروف، ارقام و نمادهای @ / . + - _ مجاز هستند.</small></span>'


class SignUpForm(UserCreationForm):
    email = forms.EmailField(label="",
                             widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'آدرس ایمیل'}))
    first_name = forms.CharField(label="", max_length=100,
                                 widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام'}))
    last_name = forms.CharField(label="", max_length=100,
                                widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام خانوادگی '}))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super(SignUpForm, self).__init__(*args, **kwargs)

        self.fields['username'].widget.attrs['class'] = 'form-control'
        self.fields['username'].widget.attrs['placeholder'] = 'نام کاربری'
        self.fields['username'].label = ''
        self.fields[
            'username'].help_text = '<span class="form-text text-muted"><small>الزامی است. حداکثر ۱۵۰ کاراکتر. فقط حروف، اعداد و نمادهای @ / . / + / - / _ مجاز هستند.</small></span>'

        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password1'].widget.attrs['placeholder'] = 'رمز عبور'
        self.fields['password1'].label = ''
        self.fields[
            'password1'].help_text = '<ul class="form-text text-muted small"><li>رمز عبور شما نباید بیش از حد به اطلاعات شخصی‌تان شبیه باشد.</li><li>رمز عبور باید حداقل ۸ کاراکتر داشته باشد.</li><li>رمز عبور نباید یکی از رمزهای رایج و قابل حدس باشد.</li><li>رمز عبور نباید فقط شامل اعداد باشد.</li></ul>'

        self.fields['password2'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].widget.attrs['placeholder'] = 'تکرار رمز عبور '
        self.fields['password2'].label = ''
        self.fields[
            'password2'].help_text = '<span class="form-text text-muted"><small>برای تأیید، همان رمز عبور قبلی را دوباره وارد کنید.</small></span>'


class ChangePasswordForm(SetPasswordForm):
    class Meta:
        model = User
        fields = ['new_password1', 'new_password2']

    def __init__(self, *args, **kwargs):
        super(ChangePasswordForm, self).__init__(*args, **kwargs)

        self.fields['new_password1'].widget.attrs['class'] = 'form-control'
        self.fields['new_password1'].widget.attrs['placeholder'] = 'رمز عبور'
        self.fields['new_password1'].label = ''
        self.fields[
            'new_password1'].help_text = '<ul class="form-text text-muted small"><li>رمز عبور شما باید حداقل ۸ کاراکتر داشته باشد</li><li>رمز عبور شما نباید یک رمز عبور رایج و متداول باشد</li><li>رمز عبور شما باید شامل اعداد و حروف باشد</li></ul>'

        self.fields['new_password2'].widget.attrs['class'] = 'form-control'
        self.fields['new_password2'].widget.attrs['placeholder'] = 'تکرار رمز عبور'
        self.fields['new_password2'].label = ''
        self.fields[
            'new_password2'].help_text = '<span class="form-text text-muted"><small>همان رمز عبور قبلی را برای تأیید دوباره وارد کنید</small></span>'


class UserInformationForm(forms.ModelForm):
    phone = forms.CharField(label="",
                            widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شماره تلفن'}),
                            required=False)
    city = forms.CharField(label="", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'استان'}),
                           required=False)
    county = forms.CharField(label="", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شهر'}),
                             required=False)
    address = forms.CharField(label="",
                              widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'آدرس '}),
                              required=False)

    class Meta:
        model = Profile
        fields = ('phone', 'city', 'county', 'address')


# forms.py

class ContactUsForm(forms.ModelForm):
    name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control text-end', 'placeholder': 'نام شما'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control text-end', 'placeholder': 'ایمیل شما'})
    )
    title = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control text-end', 'placeholder': 'موضوع پیام'})
    )
    message = forms.CharField(
        widget=forms.Textarea(
            attrs={'class': 'form-control text-end', 'placeholder': 'متن پیام شما', 'style': 'height: 120px;'})
    )

    class Meta:
        model = ContactUs
        fields = ['name', 'email', 'title', 'message']
