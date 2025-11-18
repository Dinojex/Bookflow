from django.contrib import admin
from .models import Genre, Book, Chapter


class ChapterInline(admin.TabularInline):
    model = Chapter
    extra = 1
    ordering = ['order']


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'genre', 'created_at']
    list_filter = ['genre', 'created_at']
    search_fields = ['title', 'author']
    inlines = [ChapterInline]


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ['title', 'book', 'order', 'created_at']
    list_filter = ['book', 'created_at']
    search_fields = ['title', 'book__title']
    ordering = ['book', 'order']