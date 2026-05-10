from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from ..models import Booking, BookingStatus, Room


class BookingQuery:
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


def list_bookings(db: Session, query: BookingQuery):
    stmt = (
        select(Booking)
        .join(Room)
        .options(joinedload(Booking.room).joinedload(Room.hotel))
        .order_by(Booking.created_at.desc())
    )

    if query.search:
        like = f"%{query.search}%"
        stmt = stmt.where(
            Booking.guest_name.ilike(like)
            | Booking.guest_phone.ilike(like)
            | Booking.guest_email.ilike(like)
            | Booking.notes.ilike(like)
            | Room.number.ilike(like)
        )
    if query.status:
        stmt = stmt.where(Booking.status == query.status)
    if query.room_id:
        stmt = stmt.where(Booking.room_id == query.room_id)
    if query.hotel_id:
        stmt = stmt.where(Room.hotel_id == query.hotel_id)

    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    offset = (query.page - 1) * query.page_size
    bookings = list(db.execute(stmt.offset(offset).limit(query.page_size)).scalars().all())
    return bookings, total


def get_booking(db: Session, booking_id: int) -> Booking | None:
    stmt = select(Booking).options(joinedload(Booking.room).joinedload(Room.hotel)).where(Booking.id == booking_id)
    return db.execute(stmt).scalar_one_or_none()


def create_booking(db: Session, booking: Booking) -> Booking:
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def update_booking(db: Session, booking: Booking) -> Booking:
    db.commit()
    db.refresh(booking)
    return booking


def delete_booking(db: Session, booking: Booking) -> None:
    db.delete(booking)
    db.commit()


def get_stats(db: Session) -> dict:
    base = select(func.count()).select_from(Booking)
    return {
        "total": db.execute(base).scalar_one(),
        "new": db.execute(base.where(Booking.status == BookingStatus.NEW)).scalar_one(),
        "confirmed": db.execute(base.where(Booking.status == BookingStatus.CONFIRMED)).scalar_one(),
        "checked_in": db.execute(base.where(Booking.status == BookingStatus.CHECKED_IN)).scalar_one(),
        "completed": db.execute(base.where(Booking.status == BookingStatus.COMPLETED)).scalar_one(),
        "canceled": db.execute(base.where(Booking.status == BookingStatus.CANCELED)).scalar_one(),
    }
