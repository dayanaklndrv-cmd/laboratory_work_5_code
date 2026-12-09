"""Доменные тесты book_room. Допишите тесты по TODO ниже."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room

# Все тесты этого файла получают маркер unit
pytestmark = pytest.mark.unit


def at(hour: int, minute: int = 0) -> datetime:
    """Короткая запись времени: at(10, 30) -> 2026-01-01 10:30."""
    return datetime(2026, 1, 1, hour, minute)


def test_book_room_success(fake_rooms, fake_bookings):
    booking = book_room(1, "Анна", at(10), at(11), fake_rooms, fake_bookings)

    assert fake_bookings.added == [booking]
    assert booking.room_id == 1
    assert booking.start_time == at(10)
    assert booking.end_time == at(11)


def test_book_room_unknown_room(fake_rooms, fake_bookings):
    before = list(fake_bookings.list_for_room(999))

    with pytest.raises(LookupError):
        book_room(999, "Анна", at(10), at(11), fake_rooms, fake_bookings)

    assert fake_bookings.list_for_room(999) == before


@pytest.mark.parametrize(
    "start, end",
    [
        pytest.param(at(11), at(10), id="start_after_end"),
        pytest.param(at(10), at(10), id="start_equals_end"),
    ],
)
def test_book_room_start_not_before_end(fake_rooms, fake_bookings, start, end):
    before = list(fake_bookings.list_for_room(1))

    with pytest.raises(ValueError):
        book_room(1, "Анна", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.list_for_room(1) == before


@pytest.mark.parametrize(
    "start, end, overlaps",
    [
        # Границы из задания
        pytest.param(at(9), at(10), False, id="ends_when_existing_starts"),
        pytest.param(at(11), at(12), False, id="starts_when_existing_ends"),
        pytest.param(at(10, 30), at(11, 30), True, id="overlaps_end_of_existing"),
        pytest.param(at(9, 30), at(10, 30), True, id="overlaps_start_of_existing"),
        pytest.param(at(10), at(11), True, id="same_interval"),
        pytest.param(at(9), at(12), True, id="covers_existing"),
        pytest.param(at(10, 15), at(10, 45), True, id="inside_existing"),
        # Границы, которые добавили сами
        pytest.param(at(10), at(10, 30), True, id="same_start_shorter"),
        pytest.param(at(10, 30), at(11), True, id="same_end_shorter"),
    ],
)
def test_book_room_overlap_boundaries(fake_rooms, fake_bookings, start, end, overlaps):
    # Уже существующее бронирование комнаты 1 на 10:00-11:00
    fake_bookings.add(
        Booking(room_id=1, organizer="Борис", start_time=at(10), end_time=at(11))
    )
    before = list(fake_bookings.list_for_room(1))

    if overlaps:
        with pytest.raises(ValueError):
            book_room(1, "Анна", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.list_for_room(1) == before
    else:
        booking = book_room(1, "Анна", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.list_for_room(1) == before + [booking]
        