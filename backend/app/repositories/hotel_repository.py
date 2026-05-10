from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Hotel


def list_hotels(db: Session, search: str | None = None) -> list[Hotel]:
    stmt = select(Hotel).order_by(Hotel.name)
    if search:
        stmt = stmt.where(Hotel.name.ilike(f"%{search}%") | Hotel.city.ilike(f"%{search}%"))
    return list(db.execute(stmt).scalars().all())


def get_hotel(db: Session, hotel_id: int) -> Hotel | None:
    return db.get(Hotel, hotel_id)


def create_hotel(db: Session, name: str, city: str = "", address: str = "") -> Hotel:
    hotel = Hotel(name=name, city=city, address=address)
    db.add(hotel)
    db.commit()
    db.refresh(hotel)
    return hotel
