import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from app.application.use_cases.confirm_trip_use_case import ConfirmTripUseCase
from app.domain.exceptions.trip_not_found_error import TripNotFoundError
from app.domain.ports.output_ports.notification_sender import NotificationSender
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


@pytest.fixture
def notification_sender_mock():
    return MagicMock(spec=NotificationSender)


@pytest.mark.asyncio
async def test_confirm_trip_success(uow_mock, trip_repo_mock, notification_sender_mock):
    use_case = ConfirmTripUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock,
        notification_sender=notification_sender_mock,
        email_message="Confirm your trip"
    )

    trip_id = uuid.uuid4()

    # Mock the returned trip
    trip_mock = MagicMock()
    trip_mock.id = trip_id
    trip_mock.status = False

    # Mock emails to invite
    email_mock_1 = MagicMock()
    email_mock_1.id = uuid.uuid4()
    email_mock_1.email.email = "test1@example.com"

    email_mock_2 = MagicMock()
    email_mock_2.id = uuid.uuid4()
    email_mock_2.email.email = "test2@example.com"

    trip_mock.emails_to_invite = [email_mock_1, email_mock_2]

    trip_repo_mock.get_by_id.return_value = trip_mock

    await use_case.execute(trip_id)

    # Assertions
    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    assert trip_mock.status is True
    trip_repo_mock.save.assert_awaited_once_with(trip_mock)

    assert notification_sender_mock.send_notification.call_count == 2
    uow_mock.__aenter__.assert_awaited_once()
    uow_mock.__aexit__.assert_awaited_once_with(None, None, None)


@pytest.mark.asyncio
async def test_confirm_trip_failure_trip_not_found(uow_mock, trip_repo_mock, notification_sender_mock):
    use_case = ConfirmTripUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock,
        notification_sender=notification_sender_mock,
        email_message="Confirm your trip"
    )

    trip_id = uuid.uuid4()

    trip_repo_mock.get_by_id.return_value = None

    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()
    notification_sender_mock.send_notification.assert_not_called()
