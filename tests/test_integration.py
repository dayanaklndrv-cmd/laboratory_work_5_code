"""Интеграционный тест book_room на реальной базе. Допишите тест по TODO ниже."""

from datetime import datetime

import pytest

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_saves_booking_in_database(db_session):
    # Своя комната: не зависит от демо-комнаты и не пересекается с её бронями
    room = Room(name="Тестовая комната", capacity=4)
    db_session.add(room)
    db_session.flush()  # отправляет INSERT в базу, чтобы получить room.id

    start = datetime(2026, 2, 1, 10, 0)
    end = datetime(2026, 2, 1, 11, 0)

    book_room(
        room.id,
        "Анна",
        start,
        end,
        RoomRepository(db_session),
        BookingRepository(db_session),
    )

    # Забываем объекты из памяти сессии, чтобы данные прочитались из таблицы
    db_session.expire_all()
    saved = db_session.query(Booking).filter(Booking.room_id == room.id).all()

    assert len(saved) == 1
    assert saved[0].room_id == room.id
    assert saved[0].start_time == start
    assert saved[0].end_time == end
    