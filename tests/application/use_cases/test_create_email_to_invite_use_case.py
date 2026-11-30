import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from app.application.use_cases.create_email_to_invite_use_case import CreateEmailToInviteUseCase
from app.application.dto.email_dto import EmailToInviteDTO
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
async def test_create_email_to_invite_success(uow_mock, trip_repo_mock):
    use_case = CreateEmailToInviteUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_mock = MagicMock()
    trip_repo_mock.get_by_id.return_value = trip_mock

    dto = EmailToInviteDTO(
        email="test@example.com"
    )

    result = await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_awaited_once_with(trip_mock)
    uow_mock.__aenter__.assert_awaited_once()
    uow_mock.__aexit__.assert_awaited_once_with(None, None, None)

    assert result.email == "test@example.com"
    assert result.presence is False


@pytest.mark.asyncio
async def test_create_email_to_invite_failure_trip_not_found(uow_mock, trip_repo_mock):
    use_case = CreateEmailToInviteUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_repo_mock.get_by_id.return_value = None

    dto = EmailToInviteDTO(
        email="test@example.com"
    )

    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()
