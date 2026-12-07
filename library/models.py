"""Domain models: ABC LibraryItem, Book, Magazine, User, and Loan."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

from library.enums import ItemStatus, LoanStatus
from library.mixins import JsonSerializableMixin


class LibraryItem(ABC):
    """Abstract base class for items in the library."""

    item_id: int
    title: str
    quantity: int
    status: ItemStatus

    @abstractmethod
    def max_loan_days(self) -> int:
        """Return how many days this item can be borrowed."""

    @abstractmethod
    def display_info(self) -> str:
        """Return formatted info about the item."""

    def check_availability(self) -> bool:
        return self.status == ItemStatus.AVAILABLE and self.quantity > 0

    def update_quantity(self, change: int) -> None:
        self.quantity += change
        if self.status != ItemStatus.ARCHIVED:
            self.status = ItemStatus.AVAILABLE if self.quantity > 0 else ItemStatus.BORROWED


@dataclass
class Book(LibraryItem, JsonSerializableMixin):
    """A book with stock quantity."""

    item_id: int
    title: str
    author: str
    quantity: int = 1
    status: ItemStatus = ItemStatus.AVAILABLE

    def max_loan_days(self) -> int:
        return 14

    def display_info(self) -> str:
        return (
            f"ID: {self.item_id}, Title: {self.title}, "
            f"Author: {self.author}, Available Quantity: {self.quantity}"
        )


@dataclass
class Magazine(LibraryItem, JsonSerializableMixin):
    """A magazine issue with stock quantity."""

    item_id: int
    title: str
    issue_number: int
    quantity: int = 1
    status: ItemStatus = ItemStatus.AVAILABLE

    def max_loan_days(self) -> int:
        return 7

    def display_info(self) -> str:
        return (
            f"ID: {self.item_id}, Magazine: {self.title} #{self.issue_number}, "
            f"Available Quantity: {self.quantity}"
        )


@dataclass
class User(JsonSerializableMixin):
    """A library user who can borrow and return items."""

    user_id: int
    name: str
    borrowed_items: list[int] = field(default_factory=list)


@dataclass
class Loan(JsonSerializableMixin):
    """A record of a user borrowing an item."""

    loan_id: int
    user: User
    item: LibraryItem
    issued_at: datetime
    due_at: datetime
    returned_at: datetime | None = None
    status: LoanStatus = LoanStatus.ACTIVE
