class InvalidCredentialsException(Exception):
    pass


class UserAlreadyExistsException(Exception):
    pass


class UserNotFoundException(Exception):
    pass


class TokenExpiredException(Exception):
    pass


class InvalidRoleException(Exception):
    pass


class HotelAlreadyExistsException(Exception):
    pass


class HotelNotFoundException(Exception):
    pass


class ImageNotFoundException(Exception):
    pass


class RoomAlreadyExistsException(Exception):
    pass


class RoomNotFoundException(Exception):
    pass


class BookingIsTooShortException(Exception):
    pass


class BookingIsNotAvailableException(Exception):
    pass


class BookingNotFoundException(Exception):
    pass


class BookingIsTooLongException(Exception):
    pass