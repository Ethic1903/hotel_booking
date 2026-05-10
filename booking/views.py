from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import BookingForm
from .models import Booking, Hotel, Room


class BookingListView(ListView):
	model = Booking
	template_name = "booking/booking_list.html"
	context_object_name = "booking_list"
	paginate_by = 10

	def get_queryset(self):
		queryset = (
			super()
			.get_queryset()
			.select_related("room", "room__hotel")
		)
		search_text = (self.request.GET.get("search") or "").strip()
		status_value = (self.request.GET.get("status") or "").strip()
		hotel_id = (self.request.GET.get("hotel") or "").strip()
		room_id = (self.request.GET.get("room") or "").strip()

		if search_text:
			queryset = queryset.filter(
				Q(guest_name__icontains=search_text)
				| Q(guest_phone__icontains=search_text)
				| Q(guest_email__icontains=search_text)
				| Q(notes__icontains=search_text)
				| Q(room__number__icontains=search_text)
				| Q(room__hotel__name__icontains=search_text)
			)

		if status_value:
			queryset = queryset.filter(status=status_value)
		if hotel_id:
			queryset = queryset.filter(room__hotel_id=hotel_id)
		if room_id:
			queryset = queryset.filter(room_id=room_id)
		return queryset

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["hotels"] = Hotel.objects.all().order_by("name")
		context["rooms"] = Room.objects.select_related("hotel").all().order_by("hotel__name", "number")
		context["status_choices"] = Booking.Status.choices
		context["filters"] = {
			"search": (self.request.GET.get("search") or "").strip(),
			"status": (self.request.GET.get("status") or "").strip(),
			"hotel": (self.request.GET.get("hotel") or "").strip(),
			"room": (self.request.GET.get("room") or "").strip(),
		}
		return context


class BookingCreateView(CreateView):
	model = Booking
	form_class = BookingForm
	template_name = "booking/booking_form.html"
	success_url = reverse_lazy("booking_list")


class BookingDetailView(DetailView):
	model = Booking
	template_name = "booking/booking_detail.html"
	context_object_name = "booking"


class BookingUpdateView(UpdateView):
	model = Booking
	form_class = BookingForm
	template_name = "booking/booking_form.html"
	success_url = reverse_lazy("booking_list")


class BookingDeleteView(DeleteView):
	model = Booking
	template_name = "booking/booking_confirm_delete.html"
	success_url = reverse_lazy("booking_list")
