import json
from pathlib import Path
from .models import Book


def scan_books_directory(base_path='books_data'):
    books_data = {}
    base_path = Path(base_path)

    if not base_path.exists():
        return books_data

    for genre_folder in base_path.iterdir():
        if genre_folder.is_dir():
            genre_name = genre_folder.name
            books_data[genre_name] = []

            for book_folder in genre_folder.iterdir():
                if book_folder.is_dir():
                    book_info = get_book_info(book_folder)
                    if book_info:
                        books_data[genre_name].append(book_info)

    return books_data


def get_book_info(book_path):
    meta_file = book_path / 'meta.json'
    if not meta_file.exists():
        return None

    try:
        with open(meta_file, 'r', encoding='utf-8') as f:
            meta_data = json.load(f)

        chapters_path = book_path / 'chapters'
        chapter_count = 0
        if chapters_path.exists():
            chapter_count = len([
                f for f in chapters_path.iterdir()
                if f.is_file() and f.suffix in ['.txt', '.md']
            ])

        return {
            'path': str(book_path),
            'title': meta_data.get('title', book_path.name),
            'author': meta_data.get('author', 'Неизвестный автор'),
            'description': meta_data.get('description', ''),
            'chapter_count': chapter_count,
            'has_cover': (book_path / 'cover.jpg').exists()
        }
    except Exception as e:
        print(f"Error reading book info from {book_path}: {e}")
        return None


def get_unimported_books():
    try:
        imported_books = set(
            Book.objects.values_list('title', 'author')
        )
        all_books = scan_books_directory()

        unimported = []
        for genre, books in all_books.items():
            for book in books:
                if (book['title'], book['author']) not in imported_books:
                    unimported.append(book)

        return unimported
    except Exception as e:
        print(f"Error getting unimported books: {e}")
        return []
