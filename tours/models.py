from django.db import models
from django.contrib.auth.models import User


class TourPackage(models.Model):
    title = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    hotel_name = models.CharField(max_length=200, blank=True) 
    airline_name = models.CharField(max_length=200, blank=True)
    short_description = models.CharField(max_length=300)
    description = models.TextField()
    price_per_person = models.DecimalField(max_digits=8, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    available_seats = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    image_url = models.URLField(blank=True) 

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.destination}"


class ItineraryItem(models.Model):
    tour_package = models.ForeignKey(TourPackage, on_delete=models.CASCADE, related_name='itinerary_items')
    day_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField()

    class Meta:
        ordering = ['day_number']

    def __str__(self):
        return f"Day {self.day_number}: {self.title} ({self.tour_package.title})"


class Booking(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]

    HOTEL_OPTION_CHOICES = [
        ('PACKAGE_DEFAULT', 'Use package hotel'),
        ('STANDARD', 'Standard hotel'),
        ('COMFORT', 'Comfort hotel'),
        ('LUXURY', 'Luxury hotel'),
    ]

    AIRLINE_OPTION_CHOICES = [
        ('PACKAGE_DEFAULT', 'Use package airline'),
        ('ECONOMY', 'Economy class'),
        ('PREMIUM', 'Premium economy'),
        ('BUSINESS', 'Business class'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    tour_package = models.ForeignKey(TourPackage, on_delete=models.CASCADE, related_name='bookings')
    number_of_people = models.PositiveIntegerField()

    hotel_option = models.CharField(
        max_length=20,
        choices=HOTEL_OPTION_CHOICES,
        default='PACKAGE_DEFAULT'
    )
    airline_option = models.CharField(
        max_length=20,
        choices=AIRLINE_OPTION_CHOICES,
        default='PACKAGE_DEFAULT'
    )

    special_requests = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.number_of_people * self.tour_package.price_per_person

    def __str__(self):
        return f"Booking #{self.id} by {self.user.username} for {self.tour_package.title}"
