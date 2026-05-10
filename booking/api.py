import json

from django.http import HttpResponse, HttpResponseNotAllowed, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt

from .models import Booking, Hotel, Room


def serialize_hotel(hotel: Hotel) -> dict:
    return {
        "id": hotel.id,
        "name": hotel.name,
        "city": hotel.city,
        "address": hotel.address,
    }


def serialize_room(room: Room) -> dict:
    return {
        "id": room.id,
        "hotel_id": room.hotel_id,
        "hotel_name": room.hotel.name,
        "number": room.number,
        "room_type": room.room_type,
        "capacity": room.capacity,
        "price_per_night": str(room.price_per_night),
    }


def serialize_booking(booking: Booking) -> dict:
    return {
        "id": str(booking.id),
        "guest_name": booking.guest_name,
        "guest_phone": booking.guest_phone,
        "guest_email": booking.guest_email,
        "hotel_name": booking.room.hotel.name,
        "room_number": booking.room.number,
        "room_id": booking.room_id,
        "status": booking.status,
        "check_in": booking.check_in.isoformat(),
        "check_out": booking.check_out.isoformat(),
        "notes": booking.notes,
        "created_at": booking.created_at.isoformat(),
        "updated_at": booking.updated_at.isoformat(),
        "completed_at": booking.completed_at.isoformat() if booking.completed_at else None,
    }


def get_json_body(request):
    if not request.body:
        return {}
    return json.loads(request.body.decode("utf-8"))


def error_response(message, details=None, status=400, code="validation_error"):
    payload = {
        "error": {
            "code": code,
            "message": message,
        }
    }
    if details is not None:
        payload["error"]["details"] = details
    return JsonResponse(payload, status=status)


def build_room_from_payload(payload, existing_room=None) -> Room:
    room_id = payload.get("room_id")
    hotel_name = (payload.get("hotel_name") or "").strip()
    room_number = (payload.get("room_number") or "").strip()

    if room_id:
        return get_object_or_404(Room, pk=room_id)

    if existing_room is not None and not hotel_name and not room_number:
        return existing_room

    if not hotel_name or not room_number:
        raise ValueError("Для бронирования нужны room_number и hotel_name либо room_id")

    hotel_city = (payload.get("hotel_city") or "").strip()
    hotel_address = (payload.get("hotel_address") or "").strip()

    hotel, _ = Hotel.objects.get_or_create(
        name=hotel_name,
        city=hotel_city,
        defaults={
            "address": hotel_address,
        },
    )
    if hotel_address and hotel.address != hotel_address:
        hotel.address = hotel_address
        hotel.save(update_fields=["address"])

    defaults = {
        "room_type": payload.get("room_type") or Room.RoomType.STANDARD,
        "capacity": int(payload.get("capacity") or 2),
        "price_per_night": payload.get("price_per_night") or 0,
    }
    room, _ = Room.objects.get_or_create(
        hotel=hotel,
        number=room_number,
        defaults=defaults,
    )
    return room


def apply_booking_payload(booking: Booking, payload: dict) -> None:
    if "guest_name" in payload:
        booking.guest_name = (payload.get("guest_name") or "").strip()
    if "guest_phone" in payload:
        booking.guest_phone = (payload.get("guest_phone") or "").strip()
    if "guest_email" in payload:
        booking.guest_email = (payload.get("guest_email") or "").strip()
    if "status" in payload:
        booking.status = payload.get("status") or Booking.Status.NEW
    if "check_in" in payload:
        value = payload.get("check_in")
        booking.check_in = parse_date(value) if value else None
    if "check_out" in payload:
        value = payload.get("check_out")
        booking.check_out = parse_date(value) if value else None
    if "notes" in payload:
        booking.notes = payload.get("notes") or ""


def booking_fields_valid(payload: dict) -> dict:
    errors = {}
    if not (payload.get("guest_name") or "").strip():
        errors["guest_name"] = ["Обязательное поле."]
    if not (payload.get("check_in") or "").strip():
        errors["check_in"] = ["Обязательное поле."]
    if not (payload.get("check_out") or "").strip():
        errors["check_out"] = ["Обязательное поле."]
    if not (payload.get("room_id") or (payload.get("hotel_name") and payload.get("room_number"))):
        errors["room_number"] = ["Укажите room_number и hotel_name либо room_id."]
    return errors


@csrf_exempt
def api_hotel_list(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    search_text = (request.GET.get("search") or "").strip()
    queryset = Hotel.objects.all().order_by("name")
    if search_text:
        queryset = queryset.filter(
            name__icontains=search_text
        ) | queryset.filter(
            city__icontains=search_text
        )
        queryset = queryset.distinct().order_by("name")

    results = [serialize_hotel(item) for item in queryset]
    return JsonResponse({"results": results, "count": len(results)})


@csrf_exempt
def api_room_list(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    search_text = (request.GET.get("search") or "").strip()
    hotel_id = (request.GET.get("hotel") or "").strip()
    queryset = Room.objects.select_related("hotel").all().order_by("hotel__name", "number")
    if hotel_id:
        queryset = queryset.filter(hotel_id=hotel_id)
    if search_text:
        queryset = queryset.filter(
            number__icontains=search_text
        ) | queryset.filter(
            hotel__name__icontains=search_text
        )
        queryset = queryset.distinct().select_related("hotel").order_by("hotel__name", "number")

    results = [serialize_room(item) for item in queryset]
    return JsonResponse({"results": results, "count": len(results)})


@csrf_exempt
def api_booking_list(request):
    if request.method == "GET":
        queryset = Booking.objects.select_related("room", "room__hotel").all().order_by("-created_at")
        search_text = (request.GET.get("search") or "").strip()
        status_value = (request.GET.get("status") or "").strip()
        hotel_id = (request.GET.get("hotel") or "").strip()
        room_id = (request.GET.get("room") or "").strip()

        if search_text:
            queryset = queryset.filter(
                guest_name__icontains=search_text
            ) | queryset.filter(
                guest_phone__icontains=search_text
            ) | queryset.filter(
                guest_email__icontains=search_text
            ) | queryset.filter(
                notes__icontains=search_text
            ) | queryset.filter(
                room__number__icontains=search_text
            ) | queryset.filter(
                room__hotel__name__icontains=search_text
            )
            queryset = queryset.distinct().select_related("room", "room__hotel").order_by("-created_at")

        if status_value:
            queryset = queryset.filter(status=status_value)
        if hotel_id:
            queryset = queryset.filter(room__hotel_id=hotel_id)
        if room_id:
            queryset = queryset.filter(room_id=room_id)

        total = queryset.count()
        page = max(int(request.GET.get("page") or 1), 1)
        page_size = max(int(request.GET.get("page_size") or 10), 1)
        start = (page - 1) * page_size
        stop = start + page_size
        results = [serialize_booking(item) for item in queryset[start:stop]]

        return JsonResponse({
            "count": total,
            "next": None if stop >= total else page + 1,
            "previous": None if page <= 1 else page - 1,
            "results": results,
        })

    if request.method == "POST":
        try:
            payload = get_json_body(request)
        except json.JSONDecodeError:
            return error_response("Некорректный JSON", status=400, code="invalid_json")

        errors = booking_fields_valid(payload)
        if errors:
            return error_response("Ошибка валидации", details=errors, status=400)

        try:
            room = build_room_from_payload(payload)
        except ValueError as exc:
            return error_response(str(exc), status=400)

        booking = Booking(
            room=room,
            guest_name=(payload.get("guest_name") or "").strip(),
            guest_phone=(payload.get("guest_phone") or "").strip(),
            guest_email=(payload.get("guest_email") or "").strip(),
            check_in=parse_date(payload.get("check_in")) if payload.get("check_in") else None,
            check_out=parse_date(payload.get("check_out")) if payload.get("check_out") else None,
            status=payload.get("status") or Booking.Status.NEW,
            notes=payload.get("notes") or "",
        )
        booking.save()
        return JsonResponse(serialize_booking(booking), status=201)

    return HttpResponseNotAllowed(["GET", "POST"])


@csrf_exempt
def api_booking_detail(request, pk):
    booking = get_object_or_404(Booking.objects.select_related("room", "room__hotel"), pk=pk)

    if request.method == "GET":
        return JsonResponse(serialize_booking(booking))

    if request.method in {"PATCH", "PUT"}:
        try:
            payload = get_json_body(request)
        except json.JSONDecodeError:
            return error_response("Некорректный JSON", status=400, code="invalid_json")

        if request.method == "PUT":
            errors = booking_fields_valid(payload)
            if errors:
                return error_response("Ошибка валидации", details=errors, status=400)

        try:
            if "room_id" in payload or "hotel_name" in payload or "room_number" in payload:
                booking.room = build_room_from_payload(payload, booking.room)
        except ValueError as exc:
            return error_response(str(exc), status=400)

        apply_booking_payload(booking, payload)
        booking.save()
        return JsonResponse(serialize_booking(booking))

    if request.method == "DELETE":
        booking.delete()
        return HttpResponse(status=204)

    return HttpResponseNotAllowed(["GET", "PATCH", "PUT", "DELETE"])


@csrf_exempt
def api_booking_stats(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    queryset = Booking.objects.all()
    stats = {
        "total": queryset.count(),
        "new": queryset.filter(status=Booking.Status.NEW).count(),
        "confirmed": queryset.filter(status=Booking.Status.CONFIRMED).count(),
        "checked_in": queryset.filter(status=Booking.Status.CHECKED_IN).count(),
        "completed": queryset.filter(status=Booking.Status.COMPLETED).count(),
        "canceled": queryset.filter(status=Booking.Status.CANCELED).count(),
    }
    return JsonResponse(stats)
