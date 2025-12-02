from django.contrib import admin
from .models import TourPackage, ItineraryItem, Booking


class ItineraryItemInline(admin.TabularInline):
    model = ItineraryItem
    extra = 1


@admin.register(TourPackage)
class TourPackageAdmin(admin.ModelAdmin):
    list_display = ('title', 'destination', 'start_date', 'end_date', 'price_per_person', 'available_seats', 'is_active')
    list_filter = ('destination', 'is_active', 'start_date')
    search_fields = ('title', 'destination')
    inlines = [ItineraryItemInline]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'tour_package', 'number_of_people', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'tour_package__title')
