<<<<<<< HEAD
# book_mg
=======
# Модель предметной области: Библиотека

Простой учебный проект модели предметной области библиотеки на Python (издания с количеством экземпляров, пользователи, выдачи и транзакция).

## Что внутри

- `library/enums.py` — `Enum`-статусы `ItemStatus` (`available`, `borrowed`, `archived`) и `LoanStatus` (`active`, `returned`).
- `library/exceptions.py` — иерархия исключений от `LibraryError`: `BookNotAvailable`, `BookNotFound`, `UserNotFound`, `InvalidReturnError`.
- `library/mixins.py` — `JsonSerializableMixin` (методы `to_dict()` и `to_json()`).
- `library/models.py` — абстрактный базовый класс `LibraryItem(ABC)` (`max_loan_days()`, `display_info()`), две `dataclass`-реализации (`Book`, `Magazine`), а также `User` и `Loan`.
- `library/service.py` — класс `Library` и контекстный менеджер `LoanTransaction` (`__enter__`/`__exit__` с откатом состояния при ошибке).
- `demo.py` — сценарий: создать → выдать → вернуть → попытаться выдать недоступное (ошибка обработана).
- `tests/test_library.py` — модульные тесты (`unittest`).

## Где выбрана композиция вместо наследования и почему

1. **`Library` хранит списки `items`, `users`, `loans`, а не наследуется от `list` или моделей.**
   Библиотека *содержит* книги, пользователей и записи о выдачах, но не *является* ни списком, ни книгой. Это позволяет разделять хранение, поиск и правила выдачи без запутанной иерархии.

2. **`Loan` содержит ссылки на `user: User` и `item: LibraryItem` вместо наследования.**
   Выдача связывает конкретного пользователя и издание на срок (`issued_at`, `due_at`, `returned_at`), но не является ни пользователем, ни книгой.

3. **`LoanTransaction` оборачивает `Library` как контекстный менеджер.**
   Транзакция отвечает только за сохранение снимка состояния и откат при исключении, не усложняя сам класс `Library`.

Наследование применено там, где есть отношение «является»: `Book` и `Magazine` наследуют от `LibraryItem(ABC)`, а `JsonSerializableMixin` добавляет сериализацию в JSON к `dataclass`-сущностям.

## Как запустить

Запуск демонстрации:

```bash
python3 demo.py
```

Запуск тестов:

```bash
python3 -m unittest discover -s tests -v
```
>>>>>>> origin/master
