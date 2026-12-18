from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Doctor, TimeSlot


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'


class RegisterForm(BootstrapMixin, UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('first_name', 'last_name', 'email', 'username')


class LoginForm(BootstrapMixin, AuthenticationForm):
    pass


class DoctorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialty', 'qualifications', 'experience', 'fee', 'room', 'bio']
        labels = {'fee': 'Consultation fee (BHD)', 'experience': 'Years of experience'}
        widgets = {'bio': forms.Textarea(attrs={'rows': 3})}


class SlotForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = TimeSlot
        fields = ['doctor', 'date', 'time']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
                   'time': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M')}

    def clean(self):
        data = super().clean()
        date, time = data.get('date'), data.get('time')
        now = timezone.localtime()
        if date and time and (date, time) <= (now.date(), now.time()):
            raise forms.ValidationError('A slot must be in the future.')
        return data


class BookingForm(BootstrapMixin, forms.Form):
    phone = forms.RegexField(r'^\+?[0-9 ]{8,20}$', max_length=20,
        widget=forms.TextInput(attrs={'type': 'tel', 'placeholder': '+973 3XXXXXXX'}),
        error_messages={'invalid': 'Enter a valid phone number (digits and optional +).'})
    reason = forms.CharField(max_length=200, label='Reason for your visit',
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Briefly describe the reason for your appointment.'}))

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not 8 <= sum(c.isdigit() for c in phone) <= 15:
            raise forms.ValidationError('Enter 8 to 15 digits.')
        return phone
