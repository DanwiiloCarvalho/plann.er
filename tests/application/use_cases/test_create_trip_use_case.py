import pytest
from unittest.mock import AsyncMock, MagicMock
from app.application.use_cases.create_trip_use_case import CreateTripUseCase
from app.application.dto.trip_dto import CreateTripDTO
from app.application.dto.email_dto import EmailToInviteDTO
from app.domain.ports.output_ports.notification_sender import NotificationSender
from app.domain.ports.output_ports.trip_repository import TripRepository
from app.domain.ports.output_ports.unit_of_work import UnitOfWork
from app.domain.exceptions.trip_start_date_in_past_error import TripStartDateInPastError
from datetime import date, datetime, timedelta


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
async def test_create_trip_success(uow_mock, trip_repo_mock, notification_sender_mock):
    use_case = CreateTripUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock,
        notification_sender=notification_sender_mock,
        email_message="You are invited"
    )

    start_date = datetime.now()
    end_date = start_date + timedelta(days=5)

    dto = CreateTripDTO(
        destination="Paris",
        start_date=start_date,
        end_date=end_date,
        owner_name="John Doe",
        owner_email="john@example.com",
        emails_to_invite=[EmailToInviteDTO(email="jane@example.com")]
    )

    result = await use_case.execute(dto)

    assert result.destination == "Paris"
    assert result.owner_name == "John Doe"
    assert result.owner_email == "john@example.com"
    assert result.start_date == start_date
    assert result.end_date == end_date

    trip_repo_mock.save.assert_awaited_once()
    notification_sender_mock.send_notification.assert_called_once()

    # Assert send_notification was called with owner email
    args, kwargs = notification_sender_mock.send_notification.call_args
    assert "john@example.com" in args[0]


@pytest.mark.asyncio
async def test_create_trip_failure_start_date_in_past(uow_mock, trip_repo_mock, notification_sender_mock):
    use_case = CreateTripUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock,
        notification_sender=notification_sender_mock,
        email_message="You are invited"
    )

    start_date = date.today() - timedelta(days=1)
    end_date = start_date + timedelta(days=5)

    dto = CreateTripDTO(
        destination="Paris",
        start_date=start_date,
        end_date=end_date,
        owner_name="John Doe",
        owner_email="john@example.com",
        emails_to_invite=[]
    )

    with pytest.raises(TripStartDateInPastError):
        await use_case.execute(dto)

    uow_mock.__aenter__.assert_not_awaited()
    trip_repo_mock.save.assert_not_called()
    notification_sender_mock.send_notification.assert_not_called()


@pytest.mark.asyncio
async def test_create_trip_failure_repository_error(uow_mock, trip_repo_mock, notification_sender_mock):
    trip_repo_mock.save.side_effect = Exception("Database error")

    use_case = CreateTripUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock,
        notification_sender=notification_sender_mock,
        email_message="You are invited"
    )

    start_date = datetime.now()
    end_date = start_date + timedelta(days=5)

    dto = CreateTripDTO(
        destination="Paris",
        start_date=start_date,
        end_date=end_date,
        owner_name="John Doe",
        owner_email="john@example.com",
        emails_to_invite=[]
    )

    with pytest.raises(Exception, match="Database error"):
        await use_case.execute(dto)

    trip_repo_mock.save.assert_awaited_once()
    notification_sender_mock.send_notification.assert_not_called()
