import pytest

from main import BooksCollector


@pytest.fixture
def collector():
    return BooksCollector()


@pytest.fixture
def library(collector):
    for title, genre in [
        ("Дюна", "Фантастика"),
        ("Солярис", "Фантастика"),
        ("Оно", "Ужасы"),
        ("Шерлок Холмс", "Детективы"),
        ("Шрек", "Мультфильмы"),
        ("Ревизор", "Комедии"),
    ]:
        collector.add_new_book(title)
        collector.set_book_genre(title, genre)
    collector.add_new_book("Без жанра")
    return collector


class TestBooksCollector:
    @pytest.mark.parametrize("title, expected", [
        ("", {}),
        ("Я", {"Я": ""}),
        ("А" * 40, {"А" * 40: ""}),
        ("А" * 41, {}),
    ])
    def test_add_new_book_title_length_boundaries(self, collector, title, expected):
        collector.add_new_book(title)
        assert collector.books_genre == expected

    def test_add_new_book_duplicate_preserves_genre(self, collector):
        collector.add_new_book("Дюна")
        collector.set_book_genre("Дюна", "Фантастика")
        collector.add_new_book("Дюна")
        assert collector.books_genre == {"Дюна": "Фантастика"}

    @pytest.mark.parametrize("title, genre, expected", [
        ("Оно", "Ужасы", {"Оно": "Ужасы"}),
        ("Оно", "Поэзия", {"Оно": ""}),
        ("Дюна", "Фантастика", {"Оно": ""}),
    ])
    def test_set_book_genre_requires_known_book_and_genre(
        self, collector, title, genre, expected
    ):
        collector.add_new_book("Оно")
        collector.set_book_genre(title, genre)
        assert collector.books_genre == expected

    @pytest.mark.parametrize("title, expected", [
        ("Оно", "Ужасы"),
        ("Без жанра", ""),
        ("Гамлет", None),
    ])
    def test_get_book_genre_by_title(self, library, title, expected):
        assert library.get_book_genre(title) == expected

    @pytest.mark.parametrize("genre, expected", [
        ("Фантастика", ["Дюна", "Солярис"]),
        ("Поэзия", []),
        ("", []),
    ])
    def test_get_books_with_specific_genre_only_matches(self, library, genre, expected):
        assert sorted(library.get_books_with_specific_genre(genre)) == expected

    def test_get_books_genre_returns_full_dictionary(self, collector):
        collector.add_new_book("Дюна")
        collector.add_new_book("Оно")
        collector.set_book_genre("Оно", "Ужасы")
        assert collector.get_books_genre() == {"Дюна": "", "Оно": "Ужасы"}

    def test_get_books_for_children_only_unrestricted_genres(self, library):
        assert sorted(library.get_books_for_children()) == [
            "Дюна", "Ревизор", "Солярис", "Шрек"
        ]

    @pytest.mark.parametrize("titles, expected", [
        (["Дюна"], ["Дюна"]),
        (["Дюна", "Дюна"], ["Дюна"]),
        (["Гамлет"], []),
    ])
    def test_add_book_in_favorites_only_known_books_once(self, library, titles, expected):
        for title in titles:
            library.add_book_in_favorites(title)
        assert library.favorites == expected

    @pytest.mark.parametrize("title, expected", [
        ("Дюна", ["Оно"]),
        ("Шрек", ["Дюна", "Оно"]),
    ])
    def test_delete_book_from_favorites_keeps_other_books(self, library, title, expected):
        library.add_book_in_favorites("Дюна")
        library.add_book_in_favorites("Оно")
        library.delete_book_from_favorites(title)
        assert library.favorites == expected

    def test_get_list_of_favorites_books_returns_all_favorites(self, library):
        library.add_book_in_favorites("Оно")
        library.add_book_in_favorites("Шрек")
        assert library.get_list_of_favorites_books() == ["Оно", "Шрек"]
