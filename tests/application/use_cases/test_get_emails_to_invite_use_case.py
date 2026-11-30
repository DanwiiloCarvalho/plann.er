import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from app.application.use_cases.get_emails_to_invite_use_case import GetEmailsToInviteUseCase
from app.domain.exceptions.trip_not_found_error import TripNotFoundError
from app.domain.ports.output_ports.trip_repository import TripRepository

@pytest.fixture
def trip_repo_mock():
    return AsyncMock(spec=TripRepository)

@pytest.mark.asyncio
async def test_get_emails_to_invite_success(trip_repo_mock):
    use_case = GetEmailsToInviteUseCase(
        trip_repo=trip_repo_mock
    )
    
    trip_id = uuid.uuid4()
    
    trip_mock = MagicMock()
    
    email_mock_1 = MagicMock()
    email_mock_1.id = uuid.uuid4()
    email_mock_1.fullname = "John Doe"
    email_mock_1.email.email = "john@example.com"
    email_mock_1.presence = True
    
    email_mock_2 = MagicMock()
    email_mock_2.id = uuid.uuid4()
    email_mock_2.fullname = "Jane Doe"
    email_mock_2.email.email = "jane@example.com"
    email_mock_2.presence = False
    
    trip_mock.emails_to_invite = [email_mock_1, email_mock_2]
    trip_repo_mock.get_by_id.return_value = trip_mock
    
    result = await use_case.execute(trip_id)
    
    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    
    assert len(result) == 2
    assert result[0].fullname == "John Doe"
    assert result[0].email == "john@example.com"
    assert result[0].presence is True
    
    assert result[1].fullname == "Jane Doe"
    assert result[1].email == "jane@example.com"
    assert result[1].presence is False

@pytest.mark.asyncio
async def test_get_emails_to_invite_failure_trip_not_found(trip_repo_mock):
    use_case = GetEmailsToInviteUseCase(
        trip_repo=trip_repo_mock
    )
    
    trip_id = uuid.uuid4()
    
    trip_repo_mock.get_by_id.return_value = None
    
    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id)
        
    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
