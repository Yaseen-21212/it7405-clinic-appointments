from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Doctor, TimeSlot


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs['class'] = 'form-select' if is_select else 'form-control'


class RegisterForm(BootstrapMixin, UserCreationForm):
    pass


class DoctorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialty']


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
    phone = forms.RegexField(r'^\+?[0-9 ]{8,15}$', error_messages={
        'invalid': 'Enter 8 to 15 digits.'})
    reason = forms.CharField(max_length=200)
