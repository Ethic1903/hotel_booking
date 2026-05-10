from sqlalchemy.orm import Session

from ..repositories import hotel_repository


def list_hotels(db: Session, search: str | None = None):
    return hotel_repository.list_hotels(db, search=search)


def create_hotel(db: Session, name: str, city: str = "", address: str = ""):
    return hotel_repository.create_hotel(db, name=name, city=city, address=address)
