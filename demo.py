"""Demo script: create -> borrow -> return -> try unavailable (error handled)."""

from library import (
    Book,
    BookNotAvailable,
    ItemStatus,
    Library,
    LibraryError,
    Magazine,
    User,
)


def main() -> None:
    # 1. Create library, books/magazines, and users
    print("=== 1. Create ===")
    library = Library()

    book1 = Book(1, "Harry Potter and the Philosopher's Stone", "J.K. Rowling", quantity=2)
    book2 = Book(2, "The Hobbit", "J.R.R. Tolkien", quantity=1)
    book3 = Book(3, "1984", "George Orwell", quantity=0, status=ItemStatus.ARCHIVED)
    magazine1 = Magazine(4, "Python Weekly", issue_number=42, quantity=3)

    for item in (book1, book2, book3, magazine1):
        library.add_item(item)

    user1 = User(1, "Geek_1")
    user2 = User(2, "Geek_2")
    library.register_user(user1)
    library.register_user(user2)

    library.list_items()

    # 2. Borrow items inside a transaction context manager
    print("\n=== 2. Borrow ===")
    with library.transaction():
        loan1 = library.borrow_item(user_id=1, item_id=2)  # The Hobbit (qty: 1 -> 0)
        loan2 = library.borrow_item(user_id=1, item_id=4)  # Python Weekly (qty: 3 -> 2)
        print(f"{loan1.user.name} borrowed '{loan1.item.title}' (due {loan1.due_at.date()})")
        print(f"{loan2.user.name} borrowed '{loan2.item.title}' (due {loan2.due_at.date()})")
    print(f"The Hobbit quantity={library.find_item(2).quantity}, status={library.find_item(2).status.value}")

    # 3. Return an item
    print("\n=== 3. Return ===")
    returned = library.return_item(user_id=1, item_id=2)
    print(
        f"{returned.user.name} returned '{returned.item.title}' -> "
        f"quantity={library.find_item(2).quantity}, status={library.find_item(2).status.value}"
    )

    # 4. Try to borrow unavailable items (errors handled)
    print("\n=== 4. Try to borrow unavailable ===")
    # Case A: Archived item
    try:
        library.borrow_item(user_id=2, item_id=3)
    except BookNotAvailable as err:
        print(f"Handled BookNotAvailable (archived): {err}")

    # Case B: Last copy gets borrowed, then another user tries to borrow it
    library.borrow_item(user_id=2, item_id=2)
    try:
        library.borrow_item(user_id=1, item_id=2)
    except BookNotAvailable as err:
        print(f"Handled BookNotAvailable (out of stock): {err}")

    # Case C: Failed transaction rolls back book1 quantity to 2
    try:
        with library.transaction():
            library.borrow_item(user_id=1, item_id=1)  # qty 2 -> 1
            library.borrow_item(user_id=1, item_id=2)  # fails -> triggers rollback
    except LibraryError as err:
        print(f"Transaction failed and rolled back ({err})")
        print(f"Harry Potter quantity after rollback: {library.find_item(1).quantity}")

    # 5. JSON output from JsonSerializableMixin
    print("\n=== 5. JSON serialization (Mixin) ===")
    print(library.find_item(1).to_json())


if __name__ == "__main__":
    main()
