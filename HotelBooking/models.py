# HotelBooking/models.py

from django.db import models
from django.core.exceptions import ValidationError
from django.urls import reverse

class Room(models.Model):
    ROOM_TYPES = [
        ("single", "Single"),
        ("double", "Double"),
        ("suite", "Suite"),
    ]
    number = models.CharField(max_length=20, unique=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"Room {self.number} ({self.get_room_type_display()})"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("BOOKED", "Booked"),
        ("CANCELLED", "Cancelled"),
        ("CHECKED_IN", "Checked In"),
        ("CHECKED_OUT", "Checked Out"),
    ]

    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="bookings")
    guest_name = models.CharField(max_length=100)
    guest_email = models.EmailField(blank=True, null=True)
    guest_phone = models.CharField(max_length=20, blank=True, null=True)
    check_in = models.DateField()
    check_out = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="BOOKED")
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-check_in"]
        # You could enforce constraints or unique together if needed

    def clean(self):
        # Basic date validation
        if self.check_in and self.check_out:
            if self.check_in >= self.check_out:
                raise ValidationError("Check-out date must be after check-in date.")
        # Overlap check: avoid double-booking same room for overlapping periods
        # Only check if it's an existing booking or new booking
        qs = Booking.objects.filter(room=self.room).exclude(pk=self.pk)
        # Overlap logic: (new.check_in < existing.check_out) and (new.check_out > existing.check_in)
        overlapping = qs.filter(
            check_in__lt=self.check_out,
            check_out__gt=self.check_in,
        )
        if overlapping.exists():
            raise ValidationError("This room is already booked for the selected dates.")

    @property
    def nights(self):
        return (self.check_out - self.check_in).days if (self.check_out and self.check_in) else 0

    @property
    def total(self):
        return self.nights * self.room.price_per_night

    def __str__(self):
        return f"Booking {self.pk} – {self.guest_name} in Room {self.room.number}"

    def get_absolute_url(self):
        return reverse("hotel:booking_update", kwargs={"pk": self.pk})
