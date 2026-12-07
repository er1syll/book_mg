"""Custom exception hierarchy for the library."""


class LibraryError(Exception):
    """Base exception for all library errors."""


class BookNotAvailable(LibraryError):
    """Raised when an item has 0 quantity or is archived."""


class BookNotFound(LibraryError):
    """Raised when an item ID does not exist in the library."""


class UserNotFound(LibraryError):
    """Raised when a user ID is not registered in the library."""


class InvalidReturnError(LibraryError):
    """Raised when a user tries to return an item they did not borrow."""
