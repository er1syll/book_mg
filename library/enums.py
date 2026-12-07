"""Status enums for the library domain."""

from enum import Enum


class ItemStatus(str, Enum):
    """Availability status of a library item."""

    AVAILABLE = "available"
    BORROWED = "borrowed"
    ARCHIVED = "archived"


class LoanStatus(str, Enum):
    """Status of a loan record."""

    ACTIVE = "active"
    RETURNED = "returned"
