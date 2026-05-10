from django.contrib import admin

from .models import Booking, Hotel, Room


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
	list_display = ("name", "city", "address")
	search_fields = ("name", "city", "address")


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
	list_display = ("number", "hotel", "room_type", "capacity", "price_per_night")
	list_filter = ("room_type", "hotel")
	search_fields = ("number", "hotel__name")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ("guest_name", "room", "status", "check_in", "check_out", "created_at")
	list_filter = ("status", "room__hotel")
	search_fields = ("guest_name", "guest_phone", "guest_email", "room__number")
