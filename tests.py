import pytest

import data


class TestBooksCollector:
    @pytest.mark.parametrize("title, valid", [
        ("", False),
        ("Я", True),
        ("А" * 40, True),
        ("А" * 41, False),
    ])
    def test_add_new_book_title_length_boundaries(self, collector, title, valid):
        collector.add_new_book(title)
        expected = {title: data.NO_GENRE} if valid else {}
        assert collector.books_genre == expected

    def test_add_new_book_duplicate_preserves_genre(self, with_book):
        with_book.set_book_genre(data.DUNE, data.SCIENCE_FICTION)
        with_book.add_new_book(data.DUNE)
        assert with_book.books_genre == {data.DUNE: data.SCIENCE_FICTION}

    @pytest.mark.parametrize("title, genre, expected_genre", [
        (data.DUNE, data.SCIENCE_FICTION, data.SCIENCE_FICTION),
        (data.DUNE, data.UNKNOWN_GENRE, data.NO_GENRE),
        (data.MISSING_BOOK, data.HORROR, data.NO_GENRE),
    ])
    def test_set_book_genre_requires_known_book_and_genre(
        self, with_book, title, genre, expected_genre
    ):
        with_book.set_book_genre(title, genre)
        assert with_book.books_genre == {data.DUNE: expected_genre}

    @pytest.mark.parametrize("books, title, expected", [
        ({data.DUNE: data.SCIENCE_FICTION}, data.DUNE, data.SCIENCE_FICTION),
        ({data.DUNE: data.NO_GENRE}, data.DUNE, data.NO_GENRE),
        ({}, data.MISSING_BOOK, None),
    ])
    def test_get_book_genre_by_title(self, collector, books, title, expected):
        collector.books_genre.update(books)
        assert collector.get_book_genre(title) == expected

    @pytest.mark.parametrize("books, genre, expected", [
        (
            {
                data.DUNE: data.SCIENCE_FICTION,
                data.SOLARIS: data.SCIENCE_FICTION,
                data.IT: data.HORROR,
            },
            data.SCIENCE_FICTION,
            [data.DUNE, data.SOLARIS],
        ),
        ({data.DUNE: data.SCIENCE_FICTION}, data.UNKNOWN_GENRE, []),
        ({data.UNCLASSIFIED: data.NO_GENRE}, data.NO_GENRE, []),
    ])
    def test_get_books_with_specific_genre_only_matches(
        self, collector, books, genre, expected
    ):
        collector.books_genre.update(books)
        actual = collector.get_books_with_specific_genre(genre)
        assert sorted(actual) == sorted(expected)

    def test_get_books_genre_returns_full_dictionary(self, with_book):
        with_book.add_new_book(data.IT)
        with_book.set_book_genre(data.IT, data.HORROR)
        assert with_book.get_books_genre() == {
            data.DUNE: data.NO_GENRE,
            data.IT: data.HORROR,
        }

    def test_get_books_for_children_only_unrestricted_genres(self, collector):
        for title, genre in [
            (data.DUNE, data.SCIENCE_FICTION),
            (data.SHREK, data.ANIMATION),
            (data.INSPECTOR, data.COMEDY),
            (data.IT, data.HORROR),
            (data.HOLMES, data.DETECTIVE),
        ]:
            collector.add_new_book(title)
            collector.set_book_genre(title, genre)
        collector.add_new_book(data.UNCLASSIFIED)
        expected = [data.DUNE, data.SHREK, data.INSPECTOR]
        assert sorted(collector.get_books_for_children()) == sorted(expected)

    @pytest.mark.parametrize("titles, expected", [
        ([data.DUNE], [data.DUNE]),
        ([data.DUNE, data.DUNE], [data.DUNE]),
        ([data.MISSING_BOOK], []),
    ])
    def test_add_book_in_favorites_only_known_books_once(
        self, with_book, titles, expected
    ):
        for title in titles:
            with_book.add_book_in_favorites(title)
        assert with_book.favorites == expected

    @pytest.mark.parametrize("title, expected", [
        (data.DUNE, [data.IT]),
        (data.SHREK, [data.DUNE, data.IT]),
        (data.MISSING_BOOK, [data.DUNE, data.IT]),
    ])
    def test_delete_book_from_favorites_keeps_other_books(
        self, with_book, title, expected
    ):
        with_book.add_new_book(data.IT)
        if title == data.SHREK:
            with_book.add_new_book(title)
        with_book.add_book_in_favorites(data.DUNE)
        with_book.add_book_in_favorites(data.IT)
        with_book.delete_book_from_favorites(title)
        assert with_book.favorites == expected

    def test_get_list_of_favorites_books_returns_all_favorites(self, with_book):
        with_book.add_new_book(data.IT)
        with_book.add_new_book(data.SHREK)
        with_book.add_book_in_favorites(data.IT)
        with_book.add_book_in_favorites(data.SHREK)
        assert with_book.get_list_of_favorites_books() == [data.IT, data.SHREK]
