from django.urls import path

from .api import (
    api_booking_detail,
    api_booking_list,
    api_booking_stats,
    api_hotel_list,
    api_room_list,
)

urlpatterns = [
    path("hotels/", api_hotel_list, name="api_hotel_list"),
    path("rooms/", api_room_list, name="api_room_list"),
    path("bookings/", api_booking_list, name="api_booking_list"),
    path("bookings/<int:pk>/", api_booking_detail, name="api_booking_detail"),
    path("bookings/stats/", api_booking_stats, name="api_booking_stats"),
]
