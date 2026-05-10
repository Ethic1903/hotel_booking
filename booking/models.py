from django.db import models
from django.utils import timezone


class Hotel(models.Model):
	name = models.CharField(max_length=200)
	city = models.CharField(max_length=120, blank=True)
	address = models.CharField(max_length=200, blank=True)

	class Meta:
		ordering = ["name", "city"]
		verbose_name = "Отель"
		verbose_name_plural = "Отели"

	def __str__(self) -> str:
		suffix = f", {self.city}" if self.city else ""
		return f"{self.name}{suffix}"


class Room(models.Model):
	class RoomType(models.TextChoices):
		STANDARD = "standard", "Стандарт"
		SUPERIOR = "superior", "Улучшенный"
		SUITE = "suite", "Люкс"
		FAMILY = "family", "Семейный"

	hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT, related_name="rooms")
	number = models.CharField(max_length=20)
	room_type = models.CharField(max_length=20, choices=RoomType.choices, default=RoomType.STANDARD)
	capacity = models.PositiveIntegerField(default=2)
	price_per_night = models.DecimalField(max_digits=10, decimal_places=2, default=0)

	class Meta:
		ordering = ["hotel__name", "number"]
		verbose_name = "Номер"
		verbose_name_plural = "Номера"
		unique_together = ("hotel", "number")

	def __str__(self) -> str:
		return f"{self.hotel.name} · {self.number}"


class Booking(models.Model):
	class Status(models.TextChoices):
		NEW = "new", "Новая"
		CONFIRMED = "confirmed", "Подтверждена"
		CHECKED_IN = "checked_in", "Заселение"
		COMPLETED = "completed", "Завершена"
		CANCELED = "canceled", "Отменена"

	room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="bookings")
	guest_name = models.CharField(max_length=140)
	guest_phone = models.CharField(max_length=40, blank=True)
	guest_email = models.EmailField(blank=True)
	check_in = models.DateField()
	check_out = models.DateField()
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
	notes = models.TextField(blank=True)
	completed_at = models.DateTimeField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-created_at"]
		verbose_name = "Бронирование"
		verbose_name_plural = "Бронирования"

	def __str__(self) -> str:
		return f"#{self.pk} {self.guest_name}"

	def save(self, *args, **kwargs):
		if self.status == self.Status.COMPLETED and self.completed_at is None:
			self.completed_at = timezone.now()
		elif self.status != self.Status.COMPLETED:
			self.completed_at = None
		super().save(*args, **kwargs)
