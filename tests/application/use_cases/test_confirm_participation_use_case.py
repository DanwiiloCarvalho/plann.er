import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from datetime import date
from app.application.use_cases.confirm_participation_use_case import ConfirmParticipationUseCase
from app.domain.entities.email_to_invite import EmailToInvite
from app.domain.entities.trip import Trip
from app.domain.exceptions.trip_not_found_error import TripNotFoundError
from app.domain.exceptions.unconfirmed_trip_error import UnconfirmedTripError
from app.domain.ports.output_ports.trip_repository import TripRepository
from app.domain.ports.output_ports.unit_of_work import UnitOfWork
from app.domain.value_objects.email import Email


@pytest.fixture
def uow_mock():
    uow = AsyncMock(spec=UnitOfWork)
    uow.__aenter__.return_value = uow
    uow.__aexit__.return_value = None
    return uow


@pytest.fixture
def trip_repo_mock():
    return AsyncMock(spec=TripRepository)


@pytest.mark.asyncio
async def test_confirm_participation_success(uow_mock, trip_repo_mock):
    use_case = ConfirmParticipationUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()
    email_to_invite_id = uuid.uuid4()
    fullname = "John Doe"

    trip_mock = MagicMock()
    trip_mock.confirm_guest = MagicMock()
    trip_repo_mock.get_by_id.return_value = trip_mock

    await use_case.execute(trip_id, email_to_invite_id, fullname)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_mock.confirm_guest.assert_called_once_with(
        email_to_invite_id, fullname)
    trip_repo_mock.save.assert_awaited_once_with(trip_mock)
    uow_mock.__aenter__.assert_awaited_once()
    uow_mock.__aexit__.assert_awaited_once_with(None, None, None)


@pytest.mark.asyncio
async def test_confirm_participation_failure_trip_not_found(uow_mock, trip_repo_mock):
    use_case = ConfirmParticipationUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()
    email_to_invite_id = uuid.uuid4()
    fullname = "John Doe"

    trip_repo_mock.get_by_id.return_value = None

    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id, email_to_invite_id, fullname)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()


@pytest.mark.asyncio
async def test_confirm_participation_failure_trip_not_confirmed(uow_mock, trip_repo_mock):
    use_case = ConfirmParticipationUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()
    email_to_invite_id = uuid.uuid4()
    fullname = "John Doe"

    email_to_invite = EmailToInvite(
        id=email_to_invite_id,
        email=Email("guest@example.com")
    )
    unconfirmed_trip = Trip(
        id=trip_id,
        destination="Paris",
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 10),
        owner_name="John Doe",
        owner_email=Email("owner@example.com"),
        status=False,
        emails_to_invite=[email_to_invite]
    )
    trip_repo_mock.get_by_id.return_value = unconfirmed_trip

    with pytest.raises(UnconfirmedTripError):
        await use_case.execute(trip_id, email_to_invite_id, fullname)

    assert email_to_invite.presence is False
    assert email_to_invite.fullname is None
    trip_repo_mock.save.assert_not_called()
