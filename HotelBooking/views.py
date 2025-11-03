# HotelBooking/views.py

from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, Booking
from .forms import RoomForm, BookingForm

# ---- Rooms ----

def room_list(request):
    search = request.GET.get("search", "").strip()
    rtype = request.GET.get("type", "").strip()
    available = request.GET.get("available", "")

    qs = Room.objects.all()
    if search:
        qs = qs.filter(Q(number__icontains=search) | Q(room_type__icontains=search))
    if rtype:
        qs = qs.filter(room_type=rtype)
    if available in ("true", "false"):
        qs = qs.filter(is_available=(available == "true"))

    room_types = Room.ROOM_TYPES

    return render(request, "HotelBooking/room_list.html", {
        "rooms": qs,
        "search": search,
        "rtype": rtype,
        "available": available,
        "room_types": room_types,
    })


def room_create(request):
    if request.method == "POST":
        form = RoomForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("hotel:room_list")
    else:
        form = RoomForm()
    return render(request, "HotelBooking/room_form.html", {
        "form": form,
        "title": "Add Room",
    })


def room_update(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect("hotel:room_list")
    else:
        form = RoomForm(instance=room)
    return render(request, "HotelBooking/room_form.html", {
        "form": form,
        "title": f"Edit Room {room.number}",
    })


def room_delete(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        room.delete()
        return redirect("hotel:room_list")
    return render(request, "HotelBooking/room_confirm_delete.html", {
        "room": room,
    })


# ---- Bookings ----

def booking_list(request):
    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()

    qs = Booking.objects.select_related("room").all()
    if search:
        qs = qs.filter(
            Q(guest_name__icontains=search) |
            Q(guest_email__icontains=search) |
            Q(guest_phone__icontains=search) |
            Q(room__number__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if date_from:
        qs = qs.filter(check_in__gte=date_from)
    if date_to:
        qs = qs.filter(check_out__lte=date_to)

    statuses = Booking.STATUS_CHOICES

    return render(request, "HotelBooking/booking_list.html", {
        "bookings": qs,
        "search": search,
        "status": status,
        "date_from": date_from,
        "date_to": date_to,
        "statuses": statuses,
    })


def booking_create(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                return redirect("hotel:booking_list")
            except ValidationError as e:
                form.add_error(None, e)
    else:
        form = BookingForm()
    return render(request, "HotelBooking/booking_form.html", {
        "form": form,
        "title": "Create Booking",
    })


def booking_update(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == "POST":
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            try:
                form.save()
                return redirect("hotel:booking_list")
            except ValidationError as e:
                form.add_error(None, e)
    else:
        form = BookingForm(instance=booking)
    return render(request, "HotelBooking/booking_form.html", {
        "form": form,
        "title": f"Edit Booking #{booking.pk}",
    })


def booking_delete(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == "POST":
        booking.delete()
        return redirect("hotel:booking_list")
    return render(request, "HotelBooking/booking_confirm_delete.html", {
        "booking": booking,
    })
