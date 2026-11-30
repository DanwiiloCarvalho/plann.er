import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from app.application.use_cases.confirm_participation_use_case import ConfirmParticipationUseCase
from app.domain.exceptions.trip_not_found_error import TripNotFoundError
from app.domain.ports.output_ports.trip_repository import TripRepository
from app.domain.ports.output_ports.unit_of_work import UnitOfWork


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
