import uuid
from datetime import date

import pytest

from app.domain.entities.email_to_invite import EmailToInvite
from app.domain.entities.trip import Trip
from app.domain.exceptions.email_to_invite_not_found_error import EmailToInviteNotFoundError
from app.domain.exceptions.unconfirmed_trip_error import UnconfirmedTripError
from app.domain.value_objects.email import Email


def build_email_to_invite() -> EmailToInvite:
    return EmailToInvite(
        id=uuid.uuid4(),
        email=Email('guest@example.com')
    )


def build_trip(status: bool, emails_to_invite: list[EmailToInvite]) -> Trip:
    return Trip(
        id=uuid.uuid4(),
        destination='Paris',
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 10),
        owner_name='John Doe',
        owner_email=Email('owner@example.com'),
        status=status,
        emails_to_invite=emails_to_invite
    )


def test_confirm_guest_failure_trip_not_confirmed():
    email_to_invite = build_email_to_invite()
    trip = build_trip(status=False, emails_to_invite=[email_to_invite])

    with pytest.raises(UnconfirmedTripError):
        trip.confirm_guest(email_to_invite.id, 'John Doe')

    assert email_to_invite.presence is False
    assert email_to_invite.fullname is None


def test_confirm_guest_success_confirmed_trip():
    email_to_invite = build_email_to_invite()
    trip = build_trip(status=True, emails_to_invite=[email_to_invite])

    trip.confirm_guest(email_to_invite.id, 'John Doe')

    assert email_to_invite.presence is True
    assert email_to_invite.fullname == 'John Doe'


def test_confirm_guest_failure_email_not_found():
    trip = build_trip(status=True, emails_to_invite=[])

    with pytest.raises(EmailToInviteNotFoundError):
        trip.confirm_guest(uuid.uuid4(), 'John Doe')


def test_confirm_guest_trip_not_confirmed_takes_precedence_over_email_not_found():
    trip = build_trip(status=False, emails_to_invite=[])

    with pytest.raises(UnconfirmedTripError):
        trip.confirm_guest(uuid.uuid4(), 'John Doe')
