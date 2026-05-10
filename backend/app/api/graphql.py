from datetime import date, datetime
import enum

import strawberry
from sqlalchemy.orm import Session
from strawberry.types import Info
from strawberry.schema.config import StrawberryConfig

from ..db import get_db
from ..models import Booking, BookingStatus, Hotel, Room
from ..services import booking_service, hotel_service, room_service


@strawberry.enum
class BookingStatusEnum(str, enum.Enum):
    NEW = "new"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    COMPLETED = "completed"
    CANCELED = "canceled"


@strawberry.type
class HotelType:
    id: int
    name: str
    city: str
    address: str


@strawberry.type
class RoomType:
    id: int
    hotel_id: int
    hotel_name: str
    number: str
    room_type: str
    capacity: int
    price_per_night: float


@strawberry.type
class BookingType:
    id: int
    guest_name: str
    guest_phone: str
    guest_email: str
    hotel_name: str
    room_number: str
    room_id: int
    status: BookingStatusEnum
    check_in: date
    check_out: date
    notes: str
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None


@strawberry.type
class BookingList:
    count: int
    results: list[BookingType]


@strawberry.type
class StatsType:
    total: int
    new: int
    confirmed: int
    checked_in: int
    completed: int
    canceled: int


@strawberry.input
class BookingInput:
    room_id: int
    guest_name: str
    guest_phone: str
    guest_email: str
    check_in: date
    check_out: date
    status: BookingStatusEnum = BookingStatusEnum.NEW
    notes: str = ""


@strawberry.input
class BookingUpdateInput:
    room_id: int | None = None
    guest_name: str | None = None
    guest_phone: str | None = None
    guest_email: str | None = None
    check_in: date | None = None
    check_out: date | None = None
    status: BookingStatusEnum | None = None
    notes: str | None = None


@strawberry.input
class BookingFiltersInput:
    search: str | None = None
    status: BookingStatusEnum | None = None
    hotel_id: int | None = None
    room_id: int | None = None
    page: int = 1
    page_size: int = 10


def to_booking_type(item: Booking) -> BookingType:
    return BookingType(
        id=item.id,
        guest_name=item.guest_name,
        guest_phone=item.guest_phone,
        guest_email=item.guest_email,
        hotel_name=item.room.hotel.name,
        room_number=item.room.number,
        room_id=item.room_id,
        status=BookingStatusEnum(item.status.value),
        check_in=item.check_in,
        check_out=item.check_out,
        notes=item.notes,
        created_at=item.created_at,
        updated_at=item.updated_at,
        completed_at=item.completed_at,
    )


def to_room_type(item: Room) -> RoomType:
    return RoomType(
        id=item.id,
        hotel_id=item.hotel_id,
        hotel_name=item.hotel.name,
        number=item.number,
        room_type=item.room_type,
        capacity=item.capacity,
        price_per_night=float(item.price_per_night),
    )


def to_hotel_type(item: Hotel) -> HotelType:
    return HotelType(id=item.id, name=item.name, city=item.city, address=item.address)


def get_session(info: Info) -> Session:
    return info.context["db"]


@strawberry.type
class Query:
    @strawberry.field
    def hotels(self, info: Info, search: str | None = None) -> list[HotelType]:
        db = get_session(info)
        items = hotel_service.list_hotels(db, search=search)
        return [to_hotel_type(item) for item in items]

    @strawberry.field
    def rooms(self, info: Info, search: str | None = None, hotel_id: int | None = None) -> list[RoomType]:
        db = get_session(info)
        items = room_service.list_rooms(db, search=search, hotel_id=hotel_id)
        return [to_room_type(item) for item in items]

    @strawberry.field
    def booking(self, info: Info, booking_id: int) -> BookingType | None:
        db = get_session(info)
        item = booking_service.get_booking(db, booking_id)
        return to_booking_type(item) if item else None

    @strawberry.field
    def bookings(self, info: Info, filters: BookingFiltersInput | None = None) -> BookingList:
        db = get_session(info)
        filters = filters or BookingFiltersInput()
        parsed = booking_service.BookingFilters(
            search=filters.search,
            status=BookingStatus(filters.status.value) if filters.status else None,
            hotel_id=filters.hotel_id,
            room_id=filters.room_id,
            page=filters.page,
            page_size=filters.page_size,
        )
        items, total = booking_service.list_bookings(db, parsed)
        return BookingList(count=total, results=[to_booking_type(item) for item in items])

    @strawberry.field
    def stats(self, info: Info) -> StatsType:
        db = get_session(info)
        data = booking_service.get_stats(db)
        return StatsType(**data)


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_booking(self, info: Info, payload: BookingInput) -> BookingType:
        db = get_session(info)
        item = booking_service.create_booking(
            db=db,
            room_id=payload.room_id,
            guest_name=payload.guest_name,
            guest_phone=payload.guest_phone,
            guest_email=payload.guest_email,
            check_in=payload.check_in,
            check_out=payload.check_out,
            status=BookingStatus(payload.status.value),
            notes=payload.notes,
        )
        item = booking_service.get_booking(db, item.id)
        return to_booking_type(item)

    @strawberry.mutation
    def update_booking(self, info: Info, booking_id: int, payload: BookingUpdateInput) -> BookingType:
        db = get_session(info)
        item = booking_service.get_booking(db, booking_id)
        if item is None:
            raise ValueError("Booking not found")

        updates = payload.__dict__
        clean_updates = {k: v for k, v in updates.items() if v is not None}
        if "status" in clean_updates:
            clean_updates["status"] = BookingStatus(clean_updates["status"].value)

        item = booking_service.update_booking(db, item, clean_updates)
        item = booking_service.get_booking(db, item.id)
        return to_booking_type(item)

    @strawberry.mutation
    def delete_booking(self, info: Info, booking_id: int) -> bool:
        db = get_session(info)
        item = booking_service.get_booking(db, booking_id)
        if item is None:
            return False
        booking_service.delete_booking(db, item)
        return True

    @strawberry.mutation
    def create_hotel(self, info: Info, name: str, city: str = "", address: str = "") -> HotelType:
        db = get_session(info)
        item = hotel_service.create_hotel(db, name=name, city=city, address=address)
        return to_hotel_type(item)

    @strawberry.mutation
    def create_room(
        self,
        info: Info,
        hotel_id: int,
        number: str,
        room_type: str = "standard",
        capacity: int = 2,
        price_per_night: float = 0,
    ) -> RoomType:
        db = get_session(info)
        item = room_service.create_room(
            db,
            hotel_id=hotel_id,
            number=number,
            room_type=room_type,
            capacity=capacity,
            price_per_night=price_per_night,
        )
        return to_room_type(item)


schema = strawberry.Schema(query=Query, mutation=Mutation, config=StrawberryConfig(auto_camel_case=False))


def get_context():
    db = next(get_db())
    return {"db": db}
