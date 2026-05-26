from django import forms
from .models import Order


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ('full_name', 'email', 'phone', 'address', 'city', 'postal_code', 'country', 'notes')
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ism va familiya',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+998 90 123 45 67',
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ko\'cha, uy raqami, xonadon',
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Shahar',
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '100000',
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'O\'zbekiston',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Yetkazib berish bo\'yicha izohlar (ixtiyoriy)',
                'rows': 3,
            }),
        }
        labels = {
            'full_name': 'Ism va familiya',
            'email': 'Elektron pochta',
            'phone': 'Telefon raqami',
            'address': 'Manzil',
            'city': 'Shahar',
            'postal_code': 'Pochta indeksi',
            'country': 'Mamlakat',
            'notes': 'Izoh',
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            self.fields['full_name'].initial = user.get_full_name() or user.username
            self.fields['email'].initial = user.email
            self.fields['phone'].initial = getattr(user, 'phone', '')
