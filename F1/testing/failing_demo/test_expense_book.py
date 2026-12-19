"""F1.13 build: 6 tests for ExpenseBook. Run: pytest -v"""
import pytest

from expense_book import Expense, ExpenseBook


def make_book(tmp_path):
    """A small book used by several tests. tmp_path is a fresh empty folder from pytest."""
    book = ExpenseBook(tmp_path / "expenses.json")
    book.add(Expense("2026-12-01", "Metro top-up", "travel", 200))
    book.add(Expense("2026-12-01", "Thattukada lunch", "food", 90))
    book.add(Expense("2026-12-03", "Biryani", "food", 260))
    return book


def test_new_book_is_empty(tmp_path):
    book = ExpenseBook(tmp_path / "expenses.json")
    assert book.expenses == []
    assert book.total() == 0


def test_total_adds_every_amount(tmp_path):
    book = make_book(tmp_path)
    assert book.total() == 550


def test_total_by_category(tmp_path):
    book = make_book(tmp_path)
    assert book.total_by_category() == {"travel": 200, "food": 350}


def test_negative_amount_is_refused():
    with pytest.raises(ValueError):
        Expense("2026-12-04", "Refund", "other", -50)


def test_save_then_load_gives_the_same_data(tmp_path):
    book = make_book(tmp_path)
    book.save()
    fresh = ExpenseBook(tmp_path / "expenses.json")
    fresh.load()
    assert len(fresh.expenses) == 3
    assert fresh.total() == 550


def test_missing_file_loads_as_empty(tmp_path):
    book = ExpenseBook(tmp_path / "does_not_exist.json")
    book.load()
    assert book.expenses == []
