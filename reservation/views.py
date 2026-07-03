from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from .models import Flight, Booking, Seat
from .forms import UserRegistrationForm, FlightForm


def home(request):
    flights = Flight.objects.all().order_by('departure_time')

    # Search: where user is flying from and where they want to go
    origin = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()
    if origin:
        flights = flights.filter(origin__icontains=origin)
    if destination:
        flights = flights.filter(destination__icontains=destination)

    origins = Flight.objects.values_list('origin', flat=True).distinct().order_by('origin')
    destinations = Flight.objects.values_list('destination', flat=True).distinct().order_by('destination')

    return render(request, 'home.html', {
        'flights': flights,
        'origins': origins,
        'destinations': destinations,
        'selected_origin': origin,
        'selected_destination': destination,
    })


def flight_detail(request, flight_id):
    flight = get_object_or_404(Flight, pk=flight_id)
    booked_count = flight.seats.filter(is_booked=True).count()
    return render(request, 'flight_detail.html', {
        'flight': flight,
        'booked_count': booked_count,
    })


@login_required
def book_flight(request, flight_id):
    flight = get_object_or_404(Flight, pk=flight_id)

    if request.method == 'POST':
        seat_ids = request.POST.getlist('seats')
        if not seat_ids:
            messages.error(request, "Please select at least one seat.")
            return redirect('book_flight', flight_id=flight_id)

        with transaction.atomic():
            # Lock the selected seats so two users can't book the same seat at once
            seats = list(
                Seat.objects.select_for_update()
                .filter(flight=flight, id__in=seat_ids)
            )
            if len(seats) != len(seat_ids):
                messages.error(request, "Invalid seat selection.")
                return redirect('book_flight', flight_id=flight_id)

            already_taken = [s.seat_number for s in seats if s.is_booked]
            if already_taken:
                messages.error(
                    request,
                    f"Sorry, seat(s) {', '.join(already_taken)} were just booked by someone else. Please choose again."
                )
                return redirect('book_flight', flight_id=flight_id)

            total = sum(s.price for s in seats)
            booking = Booking.objects.create(
                user=request.user,
                flight=flight,
                seats_booked=len(seats),
                total_price=total,
            )
            for seat in seats:
                seat.is_booked = True
            Seat.objects.bulk_update(seats, ['is_booked'])
            booking.seats.set(seats)

            flight.available_seats = flight.seats.filter(is_booked=False).count()
            flight.save()

        return render(request, 'confirm_booking.html', {'booking': booking})

    # GET: show the seat map
    seats = flight.seats.all()
    seat_rows = {}
    for seat in seats:
        row = ''.join(ch for ch in seat.seat_number if ch.isdigit())
        seat_rows.setdefault(row, []).append(seat)

    return render(request, 'book_flight.html', {
        'flight': flight,
        'seat_rows': seat_rows,
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_time')
    return render(request, 'my_bookings.html', {'bookings': bookings})


def is_staff_user(user):
    return user.is_staff


@user_passes_test(is_staff_user)
def add_flight(request):
    """Admin/staff page to add a new flight from the website."""
    if request.method == 'POST':
        form = FlightForm(request.POST)
        if form.is_valid():
            flight = form.save()
            messages.success(
                request,
                f"Flight {flight.flight_number} added with {flight.total_seats} seats."
            )
            return redirect('home')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FlightForm()
    return render(request, 'add_flight.html', {'form': form})


@user_passes_test(is_staff_user)
def manage_flights(request):
    """Admin page: list all flights with booking counts and delete option."""
    flights = Flight.objects.all().order_by('departure_time')
    return render(request, 'manage_flights.html', {'flights': flights})


@user_passes_test(is_staff_user)
def delete_flight(request, flight_id):
    """Admin deletes a flight (removes its seats and all user bookings on it)."""
    flight = get_object_or_404(Flight, pk=flight_id)
    if request.method == 'POST':
        info = f"{flight.airline} {flight.flight_number} ({flight.origin} → {flight.destination})"
        bookings_count = flight.booking_set.count()
        flight.delete()
        messages.success(
            request,
            f"Flight {info} deleted. {bookings_count} user booking(s) on it were cancelled."
        )
        return redirect('manage_flights')
    return render(request, 'delete_flight.html', {'flight': flight})


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful. Please log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next') or request.POST.get('next')
            return redirect(next_url or 'home')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')

    return render(request, 'login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')


@login_required
def confirm_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    return render(request, 'confirm_booking.html', {'booking': booking})
