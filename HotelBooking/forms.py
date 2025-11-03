# HotelBooking/forms.py

from django import forms
from django.core.exceptions import ValidationError
from .models import Room, Booking

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ["number", "room_type", "price_per_night", "is_available"]
        widgets = {
            "number": forms.TextInput(attrs={"class": "form-control"}),
            "room_type": forms.Select(attrs={"class": "form-select"}),
            "price_per_night": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": 0}),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["room", "guest_name", "guest_email", "guest_phone", "check_in", "check_out", "status", "notes"]
        widgets = {
            "room": forms.Select(attrs={"class": "form-select"}),
            "guest_name": forms.TextInput(attrs={"class": "form-control"}),
            "guest_email": forms.EmailInput(attrs={"class": "form-control"}),
            "guest_phone": forms.TextInput(attrs={"class": "form-control"}),
            "check_in": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "check_out": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "placeholder": "Optional", "rows": 3}),
        }

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get("check_in")
        check_out = cleaned.get("check_out")

        # Basic date check
        if check_in and check_out and check_in >= check_out:
            raise ValidationError("Check-out date must be after check-in date.")

        # Create a temporary instance to run model clean (for overlap logic, etc.)
        # Only pass valid fields
        data_for_inst = {}
        for field in self.Meta.fields:
            if field in cleaned:
                data_for_inst[field] = cleaned[field]
        if self.instance.pk:
            data_for_inst["pk"] = self.instance.pk
        # Also ensure room if present
        if "room" not in data_for_inst:
            data_for_inst["room"] = self.instance.room

        temp = Booking(**data_for_inst)
        try:
            temp.clean()
        except ValidationError as e:
            raise ValidationError(e.message_dict if hasattr(e, "message_dict") else e.messages)

        return cleaned
