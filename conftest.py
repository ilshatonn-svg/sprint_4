import pytest

from data import DUNE
from main import BooksCollector


@pytest.fixture
def collector():
    return BooksCollector()


@pytest.fixture
def with_book(collector):
    collector.add_new_book(DUNE)
    return collector
