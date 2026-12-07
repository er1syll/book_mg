"""Library management service and LoanTransaction context manager."""

from __future__ import annotations

import copy
from datetime import datetime, timedelta

from library.enums import LoanStatus
from library.exceptions import (
    BookNotAvailable,
    BookNotFound,
    InvalidReturnError,
    LibraryError,
    UserNotFound,
)
from library.models import LibraryItem, Loan, User


class Library:
    """Stores books/magazines, users, and loans using composition."""

    def __init__(self) -> None:
        self.items: list[LibraryItem] = []
        self.users: list[User] = []
        self.loans: list[Loan] = []

    def add_item(self, item: LibraryItem) -> None:
        if any(existing.item_id == item.item_id for existing in self.items):
            raise LibraryError(f"Item with ID {item.item_id} already exists")
        self.items.append(item)

    def register_user(self, user: User) -> None:
        if any(existing.user_id == user.user_id for existing in self.users):
            raise LibraryError(f"User with ID {user.user_id} already exists")
        self.users.append(user)

    def find_item(self, item_id: int) -> LibraryItem:
        for item in self.items:
            if item.item_id == item_id:
                return item
        raise BookNotFound(f"Item with ID {item_id} not found")

    def find_user(self, user_id: int) -> User:
        for user in self.users:
            if user.user_id == user_id:
                return user
        raise UserNotFound(f"User with ID {user_id} not found")

    def search_by_title(self, title: str) -> list[LibraryItem]:
        return [item for item in self.items if title.lower() in item.title.lower()]

    def list_items(self) -> None:
        if not self.items:
            print("No items available in the library.")
            return
        for item in self.items:
            print(item.display_info())

    def borrow_item(self, user_id: int, item_id: int) -> Loan:
        user = self.find_user(user_id)
        item = self.find_item(item_id)

        if not item.check_availability():
            raise BookNotAvailable(f"Sorry, '{item.title}' is not available for borrowing.")

        item.update_quantity(-1)
        user.borrowed_items.append(item.item_id)

        now = datetime.now()
        loan = Loan(
            loan_id=len(self.loans) + 1,
            user=user,
            item=item,
            issued_at=now,
            due_at=now + timedelta(days=item.max_loan_days()),
        )
        self.loans.append(loan)
        return loan

    def return_item(self, user_id: int, item_id: int) -> Loan:
        user = self.find_user(user_id)
        item = self.find_item(item_id)

        for loan in self.loans:
            if (
                loan.user.user_id == user_id
                and loan.item.item_id == item_id
                and loan.status == LoanStatus.ACTIVE
            ):
                loan.status = LoanStatus.RETURNED
                loan.returned_at = datetime.now()
                user.borrowed_items.remove(item_id)
                item.update_quantity(1)
                return loan

        raise InvalidReturnError(f"{user.name} does not have '{item.title}' borrowed.")

    def transaction(self) -> LoanTransaction:
        return LoanTransaction(self)


class LoanTransaction:
    """Context manager that rolls back library state if an error happens."""

    def __init__(self, library: Library) -> None:
        self.library = library
        self._snapshot: tuple[list[LibraryItem], list[User], list[Loan]] | None = None

    def __enter__(self) -> LoanTransaction:
        self._snapshot = copy.deepcopy(
            (self.library.items, self.library.users, self.library.loans)
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        if exc_type is not None and self._snapshot is not None:
            items, users, loans = self._snapshot
            self.library.items = items
            self.library.users = users
            self.library.loans = loans
        return False
