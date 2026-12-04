import uuid
from datetime import date, datetime
from app.application.dto.trip_dto import CreateTripDTO, CreateTripOutputDTO
from app.domain.entities.email_to_invite import EmailToInvite
from app.domain.entities.trip import Trip
from app.domain.exceptions.trip_start_date_in_past_error import TripStartDateInPastError
from app.domain.ports.input_ports.create_trip_port import CreateTripPort
from app.domain.ports.output_ports.notification_sender import NotificationSender
from app.domain.ports.output_ports.trip_repository import TripRepository
from app.domain.ports.output_ports.unit_of_work import UnitOfWork
from app.domain.value_objects.email import Email


class CreateTripUseCase(CreateTripPort):
    def __init__(
        self,
        trip_repo: TripRepository,
        uow: UnitOfWork,
        notification_sender: NotificationSender,
        email_message: str
    ) -> None:
        self.__trip_repo = trip_repo
        self.__uow = uow
        self.__notification_sender = notification_sender
        self.__email_message = email_message

    async def execute(self, trip_dto: CreateTripDTO) -> CreateTripOutputDTO:
        start_date = (
            trip_dto.start_date.date()
            if isinstance(trip_dto.start_date, datetime)
            else trip_dto.start_date
        )
        if start_date < date.today():
            raise TripStartDateInPastError

        async with self.__uow:
            emails_to_invite = [EmailToInvite(id=uuid.uuid1(), email=Email(
                email_dto.email)) for email_dto in trip_dto.emails_to_invite]
            trip = Trip(
                id=uuid.uuid1(),
                destination=trip_dto.destination,
                start_date=trip_dto.start_date,
                end_date=trip_dto.end_date,
                owner_name=trip_dto.owner_name,
                owner_email=Email(trip_dto.owner_email),
                emails_to_invite=emails_to_invite
            )

            await self.__trip_repo.save(trip)
            self.__notification_sender.send_notification(
                [trip.owner_email.email], self.__email_message + f'/{trip.id}/confirm')

            return CreateTripOutputDTO(
                id=trip.id,
                destination=trip.destination,
                start_date=trip.start_date,
                end_date=trip.end_date,
                owner_name=trip.owner_name,
                owner_email=trip.owner_email.email
            )
