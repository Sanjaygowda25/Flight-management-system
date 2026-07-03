import math
from django.db import models
from django.contrib.auth.models import User


class Flight(models.Model):
    airline = models.CharField(max_length=100, default='IndiGo')
    flight_number = models.CharField(max_length=10)
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField(blank=True, null=True)

    # Price for each seat tier
    price_low = models.DecimalField(max_digits=10, decimal_places=2, default=3000)
    price_medium = models.DecimalField(max_digits=10, decimal_places=2, default=5000)
    price_high = models.DecimalField(max_digits=10, decimal_places=2, default=8000)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        # Only set available_seats on creation (not on every update)
        if is_new or self.available_seats is None:
            self.available_seats = self.total_seats
        super().save(*args, **kwargs)
        # Auto-generate seats when the flight is first created
        if is_new:
            self.generate_seats()

    def generate_seats(self):
        """Create seat objects: front seats = High, middle = Medium, back = Low."""
        if self.seats.exists():
            return
        letters = "ABCDEF"
        high_count = max(1, round(self.total_seats * 0.2))     # first ~20%
        medium_count = max(1, round(self.total_seats * 0.3))   # next ~30%
        seats = []
        for i in range(self.total_seats):
            row = i // len(letters) + 1
            seat_number = f"{row}{letters[i % len(letters)]}"
            if i < high_count:
                tier = Seat.TIER_HIGH
            elif i < high_count + medium_count:
                tier = Seat.TIER_MEDIUM
            else:
                tier = Seat.TIER_LOW
            seats.append(Seat(flight=self, seat_number=seat_number, tier=tier))
        Seat.objects.bulk_create(seats)

    def __str__(self):
        return f"{self.airline} {self.flight_number}: {self.origin} → {self.destination}"


class Seat(models.Model):
    TIER_LOW = 'low'
    TIER_MEDIUM = 'medium'
    TIER_HIGH = 'high'
    TIER_CHOICES = [
        (TIER_LOW, 'Low'),
        (TIER_MEDIUM, 'Medium'),
        (TIER_HIGH, 'High'),
    ]

    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.CharField(max_length=5)
    tier = models.CharField(max_length=10, choices=TIER_CHOICES, default=TIER_LOW)
    is_booked = models.BooleanField(default=False)

    class Meta:
        unique_together = ('flight', 'seat_number')
        ordering = ['id']

    @property
    def price(self):
        return {
            self.TIER_LOW: self.flight.price_low,
            self.TIER_MEDIUM: self.flight.price_medium,
            self.TIER_HIGH: self.flight.price_high,
        }[self.tier]

    def __str__(self):
        return f"{self.flight.flight_number} - {self.seat_number} ({self.get_tier_display()})"


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE)
    seats = models.ManyToManyField(Seat, blank=True, related_name='bookings')
    seats_booked = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    booking_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.flight.flight_number}"
