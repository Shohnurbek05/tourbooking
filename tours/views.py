from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import UserRegistrationForm, BookingForm, TourPackageForm
from .models import TourPackage, Booking


def home(request):
    packages = TourPackage.objects.filter(is_active=True).order_by('start_date')

    destination_query = request.GET.get('destination', '').strip()
    hotel_query = request.GET.get('hotel', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()

    if destination_query:
        packages = packages.filter(destination__icontains=destination_query)
    if hotel_query:
        packages = packages.filter(hotel_name__icontains=hotel_query)

    from decimal import Decimal, InvalidOperation
    if min_price:
        try:
            packages = packages.filter(price_per_person__gte=Decimal(min_price))
        except InvalidOperation:
            pass
    if max_price:
        try:
            packages = packages.filter(price_per_person__lte=Decimal(max_price))
        except InvalidOperation:
            pass

    context = {
        'packages': packages,
        'destination_query': destination_query,
        'hotel_query': hotel_query,
        'min_price': min_price,
        'max_price': max_price,
    }
    return render(request, 'tours/home.html', context)



def package_detail(request, pk):
    tour = get_object_or_404(TourPackage, pk=pk, is_active=True)
    return render(request, 'tours/package_detail.html', {'tour': tour})


@login_required
def create_booking(request, pk):
    tour = get_object_or_404(TourPackage, pk=pk, is_active=True)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.tour_package = tour
            booking.save()
            messages.success(request, 'Booking created successfully!')
            return redirect('booking_list')
    else:
        form = BookingForm()
    return render(request, 'tours/booking_form.html', {'form': form, 'tour': tour})


@login_required
def booking_list(request):
    bookings = Booking.objects.filter(user=request.user).select_related('tour_package')
    return render(request, 'tours/booking_list.html', {'bookings': bookings})


@login_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if request.method == 'POST':
        booking.status = 'CANCELLED'
        booking.save()
        messages.info(request, 'Booking cancelled.')
        return redirect('booking_list')
    return render(request, 'tours/booking_cancel_confirm.html', {'booking': booking})


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created! You are now logged in.')
            login(request, user)
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def is_agent(user):
    return user.is_staff


@user_passes_test(is_agent)
def agent_package_list(request):
    packages = TourPackage.objects.all()
    return render(request, 'tours/agent/package_list.html', {'packages': packages})


@user_passes_test(is_agent)
def agent_package_create(request):
    if request.method == 'POST':
        form = TourPackageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tour package created.')
            return redirect('agent_package_list')
    else:
        form = TourPackageForm()
    return render(
        request,
        'tours/agent/package_form.html',
        {'form': form, 'package': None} 
    )


@user_passes_test(is_agent)
def agent_package_update(request, pk):
    package = get_object_or_404(TourPackage, pk=pk)
    if request.method == 'POST':
        form = TourPackageForm(request.POST, instance=package)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tour package updated.')
            return redirect('agent_package_list')
    else:
        form = TourPackageForm(instance=package)
    return render(request, 'tours/agent/package_form.html', {'form': form, 'package': package})


@user_passes_test(is_agent)
def agent_package_delete(request, pk):
    package = get_object_or_404(TourPackage, pk=pk)
    if request.method == 'POST':
        package.delete()
        messages.warning(request, 'Tour package deleted.')
        return redirect('agent_package_list')
    return render(request, 'tours/agent/package_confirm_delete.html', {'package': package})

@login_required
@user_passes_test(is_agent)
def agent_booking_list(request):
    status_filter = request.GET.get('status')
    bookings = Booking.objects.select_related('user', 'tour_package').order_by('-created_at')

    if status_filter in ['PENDING', 'CONFIRMED', 'CANCELLED']:
        bookings = bookings.filter(status=status_filter)

    context = {
        'bookings': bookings,
        'status_filter': status_filter,
    }
    return render(request, 'tours/agent/booking_list.html', context)


@login_required
@user_passes_test(is_agent)
def agent_booking_update_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['PENDING', 'CONFIRMED', 'CANCELLED']:
            booking.status = new_status
            booking.save()
            messages.success(
                request,
                f'Booking #{booking.id} status updated to {booking.get_status_display()}.'
            )
        else:
            messages.error(request, 'Invalid status value.')
    return redirect('agent_booking_list')



#  JSON API endpoints

def api_packages(request):
    packages = TourPackage.objects.filter(is_active=True)
    data = [
        {
            'id': p.id,
            'title': p.title,
            'destination': p.destination,
            'hotel_name': p.hotel_name,
            'airline_name': p.airline_name,
            'short_description': p.short_description,
            'price_per_person': float(p.price_per_person),
            'start_date': p.start_date.isoformat(),
            'end_date': p.end_date.isoformat(),
        }
        for p in packages
    ]
    return JsonResponse({'packages': data})



@login_required
def api_my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('tour_package')
    data = [
        {
            'id': b.id,
            'tour_package': b.tour_package.title,
            'destination': b.tour_package.destination,
            'hotel_option': b.get_hotel_option_display(),
            'airline_option': b.get_airline_option_display(),
            'status': b.status,
            'number_of_people': b.number_of_people,
            'total_price': float(b.total_price()),
            'created_at': b.created_at.isoformat(),
        }
        for b in bookings
    ]
    return JsonResponse({'bookings': data})
