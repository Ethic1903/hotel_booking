from sqlalchemy.orm import Session

from ..repositories import room_repository


def list_rooms(db: Session, search: str | None = None, hotel_id: int | None = None):
    return room_repository.list_rooms(db, search=search, hotel_id=hotel_id)


def create_room(
    db: Session,
    hotel_id: int,
    number: str,
    room_type: str = "standard",
    capacity: int = 2,
    price_per_night: float = 0,
):
    return room_repository.create_room(
        db,
        hotel_id=hotel_id,
        number=number,
        room_type=room_type,
        capacity=capacity,
        price_per_night=price_per_night,
    )
