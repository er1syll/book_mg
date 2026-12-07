"""Unit tests for the library domain model."""

import json
import unittest

from library import (
    Book,
    BookNotAvailable,
    BookNotFound,
    InvalidReturnError,
    ItemStatus,
    Library,
    LibraryError,
    LibraryItem,
    LoanStatus,
    Magazine,
    User,
    UserNotFound,
)


class TestLibrary(unittest.TestCase):
    def setUp(self) -> None:
        self.library = Library()
        self.book = Book(1, "The Hobbit", "J.R.R. Tolkien", quantity=1)
        self.magazine = Magazine(2, "Python Weekly", issue_number=10, quantity=2)
        self.user1 = User(1, "Geek_1")
        self.user2 = User(2, "Geek_2")

        self.library.add_item(self.book)
        self.library.add_item(self.magazine)
        self.library.register_user(self.user1)
        self.library.register_user(self.user2)

    def test_abc_and_implementations(self) -> None:
        with self.assertRaises(TypeError):
            LibraryItem()  # type: ignore[abstract]

        self.assertEqual(self.book.max_loan_days(), 14)
        self.assertEqual(self.magazine.max_loan_days(), 7)

        payload = json.loads(self.book.to_json())
        self.assertEqual(payload["title"], "The Hobbit")
        self.assertEqual(payload["status"], "available")

    def test_borrow_and_return_updates_quantity_and_status(self) -> None:
        loan = self.library.borrow_item(1, 1)
        self.assertEqual(self.book.quantity, 0)
        self.assertEqual(self.book.status, ItemStatus.BORROWED)
        self.assertEqual(loan.status, LoanStatus.ACTIVE)
        self.assertEqual(self.user1.borrowed_items, [1])

        returned = self.library.return_item(1, 1)
        self.assertEqual(returned.status, LoanStatus.RETURNED)
        self.assertIsNotNone(returned.returned_at)
        self.assertEqual(self.book.quantity, 1)
        self.assertEqual(self.book.status, ItemStatus.AVAILABLE)
        self.assertEqual(self.user1.borrowed_items, [])

    def test_domain_exceptions(self) -> None:
        self.library.borrow_item(1, 1)

        with self.assertRaises(BookNotAvailable) as ctx:
            self.library.borrow_item(2, 1)
        self.assertIsInstance(ctx.exception, LibraryError)

        with self.assertRaises(InvalidReturnError):
            self.library.return_item(2, 1)

        with self.assertRaises(BookNotFound):
            self.library.find_item(999)

        with self.assertRaises(UserNotFound):
            self.library.find_user(999)

    def test_transaction_rollback(self) -> None:
        self.library.borrow_item(1, 1)  # The Hobbit qty -> 0

        with self.assertRaises(BookNotAvailable):
            with self.library.transaction():
                self.library.borrow_item(2, 2)  # Magazine qty 2 -> 1
                self.library.borrow_item(2, 1)  # Fails because Hobbit qty == 0

        self.assertEqual(self.library.find_item(2).quantity, 2)
        self.assertEqual(self.library.find_user(2).borrowed_items, [])


if __name__ == "__main__":
    unittest.main()
