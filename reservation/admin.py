from django.contrib import admin
from .models import Flight, Booking, Seat

@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ('airline', 'flight_number', 'origin', 'destination', 'departure_time', 'arrival_time',
                    'total_seats', 'available_seats', 'price_low', 'price_medium', 'price_high')
    search_fields = ('airline', 'flight_number', 'origin', 'destination')
    list_filter = ('origin', 'destination', 'departure_time')

@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('flight', 'seat_number', 'tier', 'is_booked')
    list_filter = ('tier', 'is_booked', 'flight')
    search_fields = ('seat_number', 'flight__flight_number')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'flight', 'seats_booked', 'total_price', 'booking_time')
    search_fields = ('user__username', 'flight__flight_number')
    list_filter = ('flight__origin', 'flight__destination')
