from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView
from django.http import HttpResponse, JsonResponse
from django.db.models import Q
from django.db import models
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .forms import BookSearchForm, UserSettingsForm, UserUpdateForm, ProfileUpdateForm, BookmarkForm, UserBook
from .models import Book, Chapter, Genre, UserSettings, Bookmark


@login_required
def toggle_bookmark(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    chapter_id = request.GET.get('chapter_id')
    if chapter_id:
        chapter = get_object_or_404(Chapter, id=chapter_id)
        progress = (chapter.order / book.chapters.count()) * 100
    else:
        chapter = None
        progress = 0

    bookmark, created = Bookmark.objects.get_or_create(
        user=request.user,
        book=book,
        defaults={
            'chapter': chapter,
            'progress': progress
        }
    )

    if not created:
        bookmark.chapter = chapter
        bookmark.progress = progress
        bookmark.save()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if created:
            return JsonResponse({
                'status': 'added',
                'bookmark_id': bookmark.id,
                'chapter_title': chapter.title if chapter else None,
                'progress': progress
            })
        else:
            return JsonResponse({
                'status': 'updated',
                'bookmark_id': bookmark.id,
                'chapter_title': chapter.title if chapter else None,
                'progress': progress
            })

    if created:
        messages.success(request, f'Закладка для "{book.title}" создана!')
    else:
        messages.info(request, f'Закладка для "{book.title}" обновлена!')

    return redirect('books:book_detail', pk=book_id)


@login_required
def bookmark_detail(request, bookmark_id):
    bookmark = get_object_or_404(Bookmark, id=bookmark_id, user=request.user)

    if request.method == 'POST':
        form = BookmarkForm(request.POST, instance=bookmark)
        if form.is_valid():
            form.save()
            messages.success(request, 'Закладка обновлена')
            return redirect('bookmarks_list')
    else:
        form = BookmarkForm(instance=bookmark)

    return render(request, 'books/bookmark_detail.html', {
        'form': form,
        'bookmark': bookmark
    })


@login_required
def bookmarks_list(request):
    bookmarks = Bookmark.objects.filter(user=request.user).select_related('book')
    return render(request, 'books/bookmarks_list.html', {
        'bookmarks': bookmarks
    })


@login_required
def check_bookmark_status(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    bookmark = Bookmark.objects.filter(user=request.user, book=book).first()

    if bookmark:
        return JsonResponse({
            'is_bookmarked': True,
            'chapter_title': bookmark.chapter.title if bookmark.chapter else None,
            'progress': bookmark.progress
        })
    else:
        return JsonResponse({
            'is_bookmarked': False,
            'chapter_title': None,
            'progress': 0
        })


@login_required
def delete_bookmark(request, bookmark_id):
    bookmark = get_object_or_404(Bookmark, id=bookmark_id, user=request.user)
    book_title = bookmark.book.title
    bookmark.delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'deleted', 'book_title': book_title})

    messages.success(request, f'Закладка для "{book_title}" удалена')
    return redirect('books:bookmarks_list')


def get_user_profile(request):
    if hasattr(request.user, 'profile'):
        return request.user.profile
    else:
        from .models import UserProfile
        return UserProfile.objects.create(user=request.user)


def profile_context(request):
    if request.user.is_authenticated:
        return {
            'user_profile': get_user_profile(request)
        }
    return {}


@login_required
def profile(request):
    user_books = UserBook.objects.filter(user=request.user)
    books_count = user_books.count()
    books_read = user_books.filter(status='read').count()

    reading_goal = request.user.profile.reading_goal
    goal_progress = 0
    if reading_goal > 0:
        goal_progress = min(100, int((books_read / reading_goal) * 100))

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user.profile
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Ваш профиль успешно обновлен!')
            return redirect('books:profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'books_count': books_count,
        'books_read': books_read,
        'goal_progress': goal_progress,
        'reading_goal': reading_goal,
    }

    return render(request, 'books/profile.html', context)


@login_required
def profile_stats(request):
    user_books = UserBook.objects.filter(user=request.user)

    total_books = user_books.count()
    books_read = user_books.filter(status='read').count()
    books_reading = user_books.filter(status='reading').count()
    books_want_to_read = user_books.filter(status='want_to_read').count()

    genre_stats = UserBook.objects.filter(
        user=request.user,
        book__genre__isnull=False
    ).values(
        'book__genre__name'
    ).annotate(
        count=models.Count('id')
    ).order_by('-count')

    rating_stats = user_books.filter(
        rating__isnull=False
    ).values('rating').annotate(
        count=models.Count('id')
    ).order_by('rating')

    reading_goal = request.user.profile.reading_goal
    goal_progress = 0
    if reading_goal > 0:
        goal_progress = min(100, int((books_read / reading_goal) * 100))

    recent_books = user_books.filter(status='read').order_by('-date_finished')[:5]

    context = {
        'total_books': total_books,
        'books_read': books_read,
        'books_reading': books_reading,
        'books_want_to_read': books_want_to_read,
        'genre_stats': genre_stats,
        'rating_stats': rating_stats,
        'reading_goal': reading_goal,
        'goal_progress': goal_progress,
        'recent_books': recent_books,
    }
    return render(request, 'books/profile_stats.html', context)


@login_required
def profile_settings(request):
    user_settings, created = UserSettings.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        settings_form = UserSettingsForm(request.POST, instance=user_settings)

        if settings_form.is_valid():
            settings_form.save()

            request.session['user_font_size'] = settings_form.cleaned_data['font_size']
            request.session['user_font_family'] = settings_form.cleaned_data['font_family']
            request.session['user_font_weight'] = settings_form.cleaned_data['font_weight']

            messages.success(request, 'Настройки успешно сохранены!')
            return redirect('books:profile_settings')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        settings_form = UserSettingsForm(instance=user_settings)

    context = {
        'settings_form': settings_form,
    }
    return render(request, 'books/profile_settings.html', context)


def apply_user_settings(request, settings):
    request.session['user_language'] = settings.language
    request.session['user_font_size'] = settings.font_size
    request.session['user_font_family'] = settings.font_family


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать в BookFlow, {username}!')
                return redirect('books:book_list')
    else:
        form = UserCreationForm()

    return render(request, 'books/registration/register.html', {'form': form})


@login_required
def my_books(request):
    status_filter = request.GET.get('status', 'all')

    user_books = UserBook.objects.filter(user=request.user).select_related('book', 'book__genre')

    if status_filter != 'all':
        user_books = user_books.filter(status=status_filter)

    stats = {
        'total': UserBook.objects.filter(user=request.user).count(),
        'want_to_read': UserBook.objects.filter(user=request.user, status='want_to_read').count(),
        'reading': UserBook.objects.filter(user=request.user, status='reading').count(),
        'read': UserBook.objects.filter(user=request.user, status='read').count(),
        'abandoned': UserBook.objects.filter(user=request.user, status='abandoned').count(),
    }

    context = {
        'user_books': user_books,
        'stats': stats,
        'current_status': status_filter,
        'status_choices': UserBook.STATUS_CHOICES,
    }
    return render(request, 'books/my_books.html', context)


@login_required
def add_to_my_books(request, book_id):
    try:
        book = get_object_or_404(Book, id=book_id)

        if request.method == 'POST':
            status = request.POST.get('status', 'want_to_read')

            print(f"Добавление книги {book_id}, статус: {status}")

            user_book, created = UserBook.objects.get_or_create(
                user=request.user,
                book=book,
                defaults={'status': status}
            )

            if not created:
                user_book.status = status
                user_book.save()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                if created:
                    return JsonResponse({
                        'status': 'added',
                        'user_book_id': user_book.id,
                        'book_status': user_book.get_status_display()
                    })
                else:
                    return JsonResponse({
                        'status': 'updated',
                        'user_book_id': user_book.id,
                        'book_status': user_book.get_status_display()
                    })

            if created:
                messages.success(request, f'Книга "{book.title}" добавлена в вашу библиотеку!')
            else:
                messages.info(request, f'Статус книги "{book.title}" обновлен')

            return redirect('books:book_detail', pk=book_id)

        return JsonResponse({
            'form_html': f'''
            <div style="padding: 1rem;">
                <h4 style="margin-bottom: 1rem; color: #2c3e50;">Добавить "{book.title}" в мои книги</h4>
                <form id="addToMyBooksForm">
                    <div class="form-group">
                        <label for="status" style="display: block; margin-bottom: 0.5rem; font-weight: 600;">Выберите статус:</label>
                        <select name="status" style="width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 6px; font-size: 1rem; margin-bottom: 1rem;">
                            <option value="want_to_read">📖 Хочу прочитать</option>
                            <option value="reading">🔍 Читаю сейчас</option>
                            <option value="read">✅ Прочитано</option>
                            <option value="abandoned">❌ Брошено</option>
                        </select>
                    </div>
                    <div style="display: flex; gap: 0.5rem; justify-content: flex-end;">
                        <button type="button" class="btn btn-outline cancel-add-btn" style="padding: 0.5rem 1rem; border: 1px solid #ddd; border-radius: 4px; background: transparent;">Отмена</button>
                        <button type="submit" class="btn btn-primary" style="padding: 0.5rem 1.5rem; background: #3498db; color: white; border: none; border-radius: 4px;">Добавить</button>
                    </div>
                </form>
            </div>
            '''
        })

    except Exception as e:
        print(f"Ошибка при добавлении книги: {e}")
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': str(e)}, status=500)
        else:
            messages.error(request, f'Ошибка при добавлении книги: {e}')
            return redirect('books:book_detail', pk=book_id)


@login_required
def update_book_status(request, user_book_id):
    user_book = get_object_or_404(UserBook, id=user_book_id, user=request.user)

    if request.method == 'POST':
        status = request.POST.get('status')
        rating = request.POST.get('rating')
        review = request.POST.get('review', '')

        print(f"Updating book {user_book_id}: status={status}, rating={rating}")

        user_book.status = status
        user_book.rating = int(rating) if rating and rating != '' else None
        user_book.review = review

        if status == 'reading' and not user_book.date_started:
            user_book.date_started = timezone.now()
        elif status == 'read' and not user_book.date_finished:
            user_book.date_finished = timezone.now()

        user_book.save()

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'updated'})

        messages.success(request, 'Статус книги обновлен')
        return redirect('books:my_books')

    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def remove_from_my_books(request, user_book_id):
    try:
        user_book = get_object_or_404(UserBook, id=user_book_id, user=request.user)
        book_title = user_book.book.title
        removed_status = user_book.status

        user_book.delete()

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'removed',
                'book_title': book_title,
                'removed_status': removed_status
            })

        messages.success(request, f'Книга "{book_title}" удалена из вашей библиотеки')
        return redirect('books:my_books')

    except Exception as e:
        print(f"Error removing book: {e}")
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': str(e)}, status=500)
        raise


class BookListView(ListView):
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        self.form = BookSearchForm(self.request.GET or None)

        if self.form.is_valid():
            query = self.form.cleaned_data.get('query')
            genre_id = self.form.cleaned_data.get('genre')

            if query:
                import re
                escaped_query = re.escape(query)
                queryset = queryset.filter(
                    Q(title__iregex=escaped_query) |
                    Q(author__iregex=escaped_query) |
                    Q(description__iregex=escaped_query)
                )

            if genre_id:
                queryset = queryset.filter(genre_id=genre_id)

        return queryset.select_related('genre').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = self.form
        context['genres'] = Genre.objects.all()

        query = self.request.GET.get('query', '')
        genre_id = self.request.GET.get('genre', '')
        context['current_query'] = query
        context['current_genre'] = genre_id

        return context


class BookDetailView(DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['chapters'] = self.object.chapters.all()
        return context


class ChapterDetailView(DetailView):
    model = Chapter
    template_name = 'books/chapter_detail.html'
    context_object_name = 'chapter'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        chapter = self.object

        session_key = f'book_progress_{chapter.book.id}'
        self.request.session[session_key] = chapter.order

        context['book'] = chapter.book
        context['chapters'] = chapter.book.chapters.all()
        context['previous_chapter'] = chapter.get_previous_chapter()
        context['next_chapter'] = chapter.get_next_chapter()
        context['current_progress'] = self._calculate_progress(chapter)

        return context

    def _calculate_progress(self, chapter):
        total_chapters = chapter.book.chapters.count()
        if total_chapters > 0:
            return (chapter.order / total_chapters) * 100
        return 0


def simple_book_test(request, pk):
    book = get_object_or_404(Book, pk=pk)

    html = f"""
    <html>
    <head><title>Simple Test: {book.title}</title></head>
    <body style="font-family: Arial; margin: 20px;">
        <h1>Простой тест: {book.title}</h1>

        <div style="border: 2px solid #333; padding: 20px; margin: 20px 0;">
            <h3>Обложка:</h3>
    """

    if book.cover_image:
        html += f"""
            <p><strong>URL:</strong> {book.cover_image.url}</p>
            <img src="{book.cover_image.url}" style="max-width: 300px; border: 1px solid #ccc;">
        """
    else:
        html += "<p>Нет обложки</p>"

    html += f"""
        </div>

        <div>
            <a href="/book/{book.pk}/">Вернуться к обычной странице</a>
        </div>
    </body>
    </html>
    """

    return HttpResponse(html)