from django.urls import reverse
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True, verbose_name='О себе')
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='Аватар')
    reading_goal = models.IntegerField(default=0, verbose_name='Цель по книгам в год')
    books_read = models.IntegerField(default=0, verbose_name='Прочитано книг')
    favorite_genre = models.ForeignKey('Genre', on_delete=models.SET_NULL, null=True, blank=True,
                                       verbose_name='Любимый жанр')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Профиль {self.user.username}"

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'


class UserSettings(models.Model):
    FONT_SIZE_CHOICES = [
        ('small', 'Мелкий'),
        ('medium', 'Средний'),
        ('large', 'Крупный'),
    ]

    FONT_FAMILY_CHOICES = [
        ('sans-serif', 'Без засечек'),
        ('serif', 'С засечками'),
        ('monospace', 'Моноширинный'),
    ]

    FONT_WEIGHT_CHOICES = [
        ('normal', 'Обычный'),
        ('bold', 'Жирный'),
        ('lighter', 'Тонкий'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='settings'
    )
    font_size = models.CharField(
        max_length=10,
        choices=FONT_SIZE_CHOICES,
        default='medium',
        verbose_name='Размер шрифта'
    )
    font_family = models.CharField(
        max_length=15,
        choices=FONT_FAMILY_CHOICES,
        default='sans-serif',
        verbose_name='Стиль шрифта'
    )
    font_weight = models.CharField(
        max_length=10,
        choices=FONT_WEIGHT_CHOICES,
        default='normal',
        verbose_name='Жирность шрифта'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Настройки {self.user.username}"

    class Meta:
        verbose_name = 'Настройки пользователя'
        verbose_name_plural = 'Настройки пользователей'


class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(
        upload_to='book_covers/',
        blank=True,
        null=True,
        verbose_name='Обложка'
    )
    genre = models.ForeignKey(
        Genre,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.author}"

    def get_absolute_url(self):
        return reverse('book_detail', kwargs={'pk': self.pk})

    class Meta:
        ordering = ['-created_at']


class Chapter(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='chapters'
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    order = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.book.title} - Глава {self.order}: {self.title}"

    def get_absolute_url(self):
        return reverse('chapter_detail', kwargs={'pk': self.pk})

    def get_previous_chapter(self):
        return Chapter.objects.filter(
            book=self.book,
            order__lt=self.order
        ).order_by('-order').first()

    def get_next_chapter(self):
        return Chapter.objects.filter(
            book=self.book,
            order__gt=self.order
        ).order_by('order').first()

    class Meta:
        ordering = ['order']
        unique_together = ['book', 'order']


class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    book = models.ForeignKey('Book', on_delete=models.CASCADE, related_name='bookmarked_by')
    chapter = models.ForeignKey('Chapter', on_delete=models.CASCADE, null=True, blank=True)
    page_number = models.IntegerField(null=True, blank=True)
    note = models.TextField(blank=True, verbose_name='Заметка')
    progress = models.FloatField(default=0, verbose_name='Прогресс чтения (%)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'book']
        ordering = ['-updated_at']
        verbose_name = 'Закладка'
        verbose_name_plural = 'Закладки'

    def __str__(self):
        if self.chapter:
            return f"{self.user.username} - {self.book.title} (Глава {self.chapter.order})"
        return f"{self.user.username} - {self.book.title}"


class UserBook(models.Model):
    STATUS_CHOICES = [
        ('want_to_read', 'Хочу прочитать'),
        ('reading', 'Читаю'),
        ('read', 'Прочитано'),
        ('abandoned', 'Брошено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_books')
    book = models.ForeignKey('Book', on_delete=models.CASCADE, related_name='in_user_libraries')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='want_to_read')
    rating = models.IntegerField(null=True, blank=True, choices=[(i, i) for i in range(1, 6)])
    review = models.TextField(blank=True, verbose_name='Рецензия')
    date_added = models.DateTimeField(auto_now_add=True)
    date_started = models.DateTimeField(null=True, blank=True)
    date_finished = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'book']
        ordering = ['-date_added']
        verbose_name = 'Книга пользователя'
        verbose_name_plural = 'Книги пользователей'

    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.get_status_display()})"

    def save(self, *args, **kwargs):
        if self.status == 'reading' and not self.date_started:
            self.date_started = timezone.now()
        elif self.status == 'read' and not self.date_finished:
            self.date_finished = timezone.now()
        super().save(*args, **kwargs)


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()


@receiver(post_save, sender=User)
def create_user_settings(sender, instance, created, **kwargs):
    if created:
        UserSettings.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_settings(sender, instance, **kwargs):
    if hasattr(instance, 'settings'):
        instance.settings.save()