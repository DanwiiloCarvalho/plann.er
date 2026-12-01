import pytest
from unittest.mock import AsyncMock, MagicMock
import uuid
from app.application.use_cases.create_trip_link_use_case import CreateTripLinkUseCase
from app.application.dto.link_dto import LinkDTO
from app.domain.exceptions.trip_not_found_error import TripNotFoundError
from app.domain.exceptions.invalid_url_protocol_error import InvalidUrlProtocolError
from app.domain.exceptions.netloc_not_found_error import NetlocNotFoundError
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
async def test_create_trip_link_success(uow_mock, trip_repo_mock):
    use_case = CreateTripLinkUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_mock = MagicMock()
    trip_repo_mock.get_by_id.return_value = trip_mock

    dto = LinkDTO(
        link="https://www.google.com",
        title="Google"
    )

    result = await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_awaited_once_with(trip_mock)
    uow_mock.__aenter__.assert_awaited_once()
    uow_mock.__aexit__.assert_awaited_once_with(None, None, None)

    assert result.title == "Google"
    assert result.link == "https://www.google.com"


@pytest.mark.asyncio
async def test_create_trip_link_failure_trip_not_found(uow_mock, trip_repo_mock):
    use_case = CreateTripLinkUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_repo_mock.get_by_id.return_value = None

    dto = LinkDTO(
        link="https://www.google.com",
        title="Google"
    )

    with pytest.raises(TripNotFoundError):
        await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()


@pytest.mark.asyncio
async def test_create_trip_link_failure_invalid_link(uow_mock, trip_repo_mock):
    use_case = CreateTripLinkUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_mock = MagicMock()
    trip_repo_mock.get_by_id.return_value = trip_mock

    dto = LinkDTO(
        link="invalid-link",
        title="Google"
    )

    with pytest.raises(InvalidUrlProtocolError):
        await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()


@pytest.mark.asyncio
async def test_create_trip_link_failure_netloc_not_found(uow_mock, trip_repo_mock):
    use_case = CreateTripLinkUseCase(
        trip_repo=trip_repo_mock,
        uow=uow_mock
    )

    trip_id = uuid.uuid4()

    trip_mock = MagicMock()
    trip_repo_mock.get_by_id.return_value = trip_mock

    dto = LinkDTO(
        link="https://",
        title="Google"
    )

    with pytest.raises(NetlocNotFoundError):
        await use_case.execute(trip_id, dto)

    trip_repo_mock.get_by_id.assert_awaited_once_with(trip_id)
    trip_repo_mock.save.assert_not_called()
