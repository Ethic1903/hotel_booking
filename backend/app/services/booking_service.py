from datetime import datetime

from sqlalchemy.orm import Session

from ..models import Booking, BookingStatus
from ..repositories import booking_repository


class BookingFilters:
    def __init__(
        self,
        search: str | None = None,
        status: BookingStatus | None = None,
        hotel_id: int | None = None,
        room_id: int | None = None,
        page: int = 1,
        page_size: int = 10,
    ):
        self.search = search
        self.status = status
        self.hotel_id = hotel_id
        self.room_id = room_id
        self.page = max(page, 1)
        self.page_size = max(page_size, 1)


def list_bookings(db: Session, filters: BookingFilters):
    query = booking_repository.BookingQuery(
        search=filters.search,
        status=filters.status,
        hotel_id=filters.hotel_id,
        room_id=filters.room_id,
        page=filters.page,
        page_size=filters.page_size,
    )
    return booking_repository.list_bookings(db, query)


def get_booking(db: Session, booking_id: int) -> Booking | None:
    return booking_repository.get_booking(db, booking_id)


def _apply_completed_at(booking: Booking) -> None:
    if booking.status == BookingStatus.COMPLETED and booking.completed_at is None:
        booking.completed_at = datetime.utcnow()
    elif booking.status != BookingStatus.COMPLETED:
        booking.completed_at = None


def create_booking(
    db: Session,
    room_id: int,
    guest_name: str,
    guest_phone: str,
    guest_email: str,
    check_in,
    check_out,
    status: BookingStatus,
    notes: str,
) -> Booking:
    booking = Booking(
        room_id=room_id,
        guest_name=guest_name,
        guest_phone=guest_phone,
        guest_email=guest_email,
        check_in=check_in,
        check_out=check_out,
        status=status,
        notes=notes,
    )
    _apply_completed_at(booking)
    return booking_repository.create_booking(db, booking)


def update_booking(db: Session, booking: Booking, payload: dict) -> Booking:
    if "status" in payload:
        status = payload["status"]
        payload["status"] = status if isinstance(status, BookingStatus) else BookingStatus(status)
    for key, value in payload.items():
        setattr(booking, key, value)
    _apply_completed_at(booking)
    return booking_repository.update_booking(db, booking)


def delete_booking(db: Session, booking: Booking) -> None:
    booking_repository.delete_booking(db, booking)


def get_stats(db: Session) -> dict:
    return booking_repository.get_stats(db)
