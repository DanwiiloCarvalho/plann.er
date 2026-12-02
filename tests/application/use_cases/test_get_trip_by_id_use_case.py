import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from datetime import datetime
from app.application.use_cases.get_trip_by_id_use_case import GetTripByIdUseCase
from app.domain.ports.output_ports.trip_repository import TripRepository

@pytest.fixture
def trip_repo_mock():
    return AsyncMock(spec=TripRepository)

@pytest.mark.asyncio
async def test_get_trip_by_id_success(trip_repo_mock):
    use_case = GetTripByIdUseCase(
        trip_repo=trip_repo_mock
    )
    
    trip_id = uuid.uuid4()
    
    trip_mock = MagicMock()
    trip_mock.id = trip_id
    trip_mock.destination = "London"
    trip_mock.start_date = datetime.now()
    trip_mock.end_date = datetime.now()
    trip_mock.owner_name = "Alice"
    trip_mock.owner_email.email = "alice@example.com"
    
    email_mock = MagicMock()
    email_mock.fullname = "Bob"
    email_mock.email.email = "bob@example.com"
    email_mock.presence = True
    trip_mock.emails_to_invite = [email_mock]
    
    link_mock = MagicMock()
    link_mock.link.address = "https://example.com"
    link_mock.title = "Example"
    trip_mock.links = [link_mock]
    
    activity_mock = MagicMock()
    activity_mock.title = "Visit Museum"
    activity_mock.date = datetime.now()
    activity_mock.time = datetime.now().time()
    trip_mock.activities = [activity_mock]
    
    trip_repo_mock.get_by_id.return_value = trip_mock
    
    result = await use_case.execute(trip_id)
    
    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    
    assert result is not None
    assert result.id == trip_id
    assert result.destination == "London"
    assert result.owner_email == "alice@example.com"
    assert len(result.emails_to_invite) == 1
    assert result.emails_to_invite[0].email == "bob@example.com"
    assert len(result.links) == 1
    assert result.links[0].link == "https://example.com"
    assert len(result.activities) == 1
    assert result.activities[0].title == "Visit Museum"

@pytest.mark.asyncio
async def test_get_trip_by_id_not_found(trip_repo_mock):
    use_case = GetTripByIdUseCase(
        trip_repo=trip_repo_mock
    )
    
    trip_id = uuid.uuid4()
    
    trip_repo_mock.get_by_id.return_value = None
    
    result = await use_case.execute(trip_id)
    
    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    
    assert result is None
