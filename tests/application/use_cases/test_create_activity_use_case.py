import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from datetime import datetime, time
from app.application.use_cases.create_activity_use_case import CreateActivityUseCase
from app.application.dto.activity_dto import ActivityDTO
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
async def test_create_activity_success(uow_mock, trip_repo_mock):
    use_case = CreateActivityUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_mock = MagicMock()
    trip_repo_mock.get_by_id.return_value = trip_mock

    dto = ActivityDTO(
        title="Visit the Eiffel Tower",
        date=datetime.now(),
        time=time(14, 30)
    )

    result = await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_awaited_once_with(trip_mock)
    uow_mock.__aenter__.assert_awaited_once()
    uow_mock.__aexit__.assert_awaited_once_with(None, None, None)

    assert result.title == "Visit the Eiffel Tower"
    assert result.date == dto.date
    assert result.time == dto.time


@pytest.mark.asyncio
async def test_create_activity_failure_trip_not_found(uow_mock, trip_repo_mock):
    use_case = CreateActivityUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_repo_mock.get_by_id.return_value = None

    dto = ActivityDTO(
        title="Visit the Eiffel Tower",
        date=datetime.now(),
        time=time(14, 30)
    )

    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()
