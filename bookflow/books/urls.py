from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    path('', views.BookListView.as_view(), name='book_list'),
    path('book/<int:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    path('chapter/<int:pk>/', views.ChapterDetailView.as_view(), name='chapter_detail'),

    path('book/<int:book_id>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
    path('bookmark/<int:bookmark_id>/delete/', views.delete_bookmark, name='delete_bookmark'),
    path('bookmarks/', views.bookmarks_list, name='bookmarks_list'),
    path('api/check-bookmark/<int:book_id>/', views.check_bookmark_status, name='check_bookmark_status'),

    path('my-books/', views.my_books, name='my_books'),
    path('book/<int:book_id>/add-to-my-books/', views.add_to_my_books, name='add_to_my_books'),
    path('my-books/<int:user_book_id>/update/', views.update_book_status, name='update_book_status'),
    path('my-books/<int:user_book_id>/remove/', views.remove_from_my_books, name='remove_from_my_books'),

    path('profile/', views.profile, name='profile'),
    path('profile/stats/', views.profile_stats, name='profile_stats'),
    path('accounts/register/', views.register, name='register'),
    path('profile/settings/', views.profile_settings, name='profile_settings'),
]