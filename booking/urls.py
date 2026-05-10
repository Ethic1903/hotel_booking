from django.urls import path

from .views import (
    BookingCreateView,
    BookingDeleteView,
    BookingDetailView,
    BookingListView,
    BookingUpdateView,
)

urlpatterns = [
    path("", BookingListView.as_view(), name="booking_list"),
    path("bookings/new/", BookingCreateView.as_view(), name="booking_create"),
    path("bookings/<int:pk>/", BookingDetailView.as_view(), name="booking_detail"),
    path("bookings/<int:pk>/edit/", BookingUpdateView.as_view(), name="booking_update"),
    path("bookings/<int:pk>/delete/", BookingDeleteView.as_view(), name="booking_delete"),
]
