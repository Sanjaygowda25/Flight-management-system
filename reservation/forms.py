from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Flight


# Flight form for admin/staff to add flights from the site
class FlightForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = ['airline', 'flight_number', 'origin', 'destination', 'departure_time',
                  'arrival_time', 'total_seats', 'price_low', 'price_medium', 'price_high']
        widgets = {
            'airline': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. IndiGo'}),
            'flight_number': forms.TextInput(attrs={'class': 'form-control'}),
            'origin': forms.TextInput(attrs={'class': 'form-control'}),
            'destination': forms.TextInput(attrs={'class': 'form-control'}),
            'departure_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'arrival_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'total_seats': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'price_low': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'price_medium': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'price_high': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }

    def clean(self):
        cleaned = super().clean()
        dep, arr = cleaned.get('departure_time'), cleaned.get('arrival_time')
        if dep and arr and arr <= dep:
            raise forms.ValidationError("Arrival time must be after departure time.")
        return cleaned


# User registration form
class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


# Login form (optional if using Django's built-in auth views)
class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
