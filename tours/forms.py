from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Booking, TourPackage


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            'number_of_people',
            'hotel_option',
            'airline_option',
            'special_requests',
        ]
        labels = {
            'number_of_people': 'Number of travelers',
            'hotel_option': 'Hotel preference',
            'airline_option': 'Airline preference',
            'special_requests': 'Special requests (optional)',
        }



class TourPackageForm(forms.ModelForm):
    class Meta:
        model = TourPackage
        fields = [
            'title', 'destination', 'hotel_name', 'airline_name', 'short_description', 'description',
            'price_per_person', 'start_date', 'end_date',
            'available_seats', 'is_active', 'image_url'
        ]
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }
