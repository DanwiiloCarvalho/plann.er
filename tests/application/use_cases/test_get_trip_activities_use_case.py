import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from datetime import datetime, time
from app.application.use_cases.get_trip_activities_use_case import GetTripActivitiesUseCase
from app.domain.exceptions.trip_not_found_error import TripNotFoundError
from app.domain.ports.output_ports.trip_repository import TripRepository


@pytest.fixture
def trip_repo_mock():
    return AsyncMock(spec=TripRepository)


@pytest.mark.asyncio
async def test_get_trip_activities_success(trip_repo_mock):
    use_case = GetTripActivitiesUseCase(
        trip_repo=trip_repo_mock
    )

    trip_id = uuid.uuid4()

    trip_mock = MagicMock()

    activity_mock_1 = MagicMock()
    activity_mock_1.id = uuid.uuid4()
    activity_mock_1.title = "Activity 1"
    activity_mock_1.date = datetime.now()
    activity_mock_1.time = time(10, 0)

    activity_mock_2 = MagicMock()
    activity_mock_2.id = uuid.uuid4()
    activity_mock_2.title = "Activity 2"
    activity_mock_2.date = datetime.now()
    activity_mock_2.time = time(14, 0)

    trip_mock.activities = [activity_mock_1, activity_mock_2]
    trip_repo_mock.get_by_id.return_value = trip_mock

    result = await use_case.execute(trip_id)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)

    assert len(result) == 2
    assert result[0].title == "Activity 1"
    assert result[1].title == "Activity 2"
    assert result[0].id == activity_mock_1.id
    assert result[1].id == activity_mock_2.id
    assert result[0].date == activity_mock_1.date
    assert result[1].date == activity_mock_2.date
    assert result[0].time == activity_mock_1.time
    assert result[1].time == activity_mock_2.time


@pytest.mark.asyncio
async def test_get_trip_activities_failure_trip_not_found(trip_repo_mock):
    use_case = GetTripActivitiesUseCase(
        trip_repo=trip_repo_mock
    )

    trip_id = uuid.uuid4()

    trip_repo_mock.get_by_id.return_value = None

    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
