class TripCannotBeUnconfirmedError(Exception):
    def __init__(self) -> None:
        super().__init__(
            'A confirmed trip with activities or links cannot be unconfirmed.')
