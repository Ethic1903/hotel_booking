from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from ..models import Hotel, Room


def list_rooms(db: Session, search: str | None = None, hotel_id: int | None = None) -> list[Room]:
    stmt = select(Room).options(joinedload(Room.hotel)).order_by(Room.number)
    if hotel_id:
        stmt = stmt.where(Room.hotel_id == hotel_id)
    if search:
        stmt = stmt.where(
            Room.number.ilike(f"%{search}%")
            | Room.hotel.has(Hotel.name.ilike(f"%{search}%"))
        )
    return list(db.execute(stmt).scalars().all())


def get_room(db: Session, room_id: int) -> Room | None:
    return db.get(Room, room_id)


def create_room(
    db: Session,
    hotel_id: int,
    number: str,
    room_type: str = "standard",
    capacity: int = 2,
    price_per_night: float = 0,
) -> Room:
    room = Room(
        hotel_id=hotel_id,
        number=number,
        room_type=room_type,
        capacity=capacity,
        price_per_night=price_per_night,
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    return room
