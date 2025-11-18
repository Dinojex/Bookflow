from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, Bookmark, UserBook, UserSettings


class BookSearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        label='Поиск книг',
        widget=forms.TextInput(attrs={
            'placeholder': 'Название, автор или описание...',
            'class': 'form-control search-input',
            'autocomplete': 'off'
        })
    )
    genre = forms.ChoiceField(
        required=False,
        label='Жанр',
        choices=(),
        widget=forms.Select(attrs={
            'class': 'form-control genre-select',
            'id': 'genre-filter'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Genre
        genre_choices = [('', 'Все жанры')] + [
            (genre.id, genre.name) for genre in Genre.objects.all()
        ]
        self.fields['genre'].choices = genre_choices


class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(label='Email')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'birth_date', 'avatar', 'reading_goal']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Расскажите о себе...'}),
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'bio': 'О себе',
            'birth_date': 'Дата рождения',
            'avatar': 'Аватар',
            'reading_goal': 'Цель по книгам в год',
        }


class UserSettingsForm(forms.ModelForm):
    font_size = forms.ChoiceField(
        choices=UserSettings.FONT_SIZE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'font-size-choices'}),
        label='Размер шрифта',
        required=True
    )

    font_family = forms.ChoiceField(
        choices=UserSettings.FONT_FAMILY_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'font-family-choices'}),
        label='Стиль шрифта',
        required=True
    )

    font_weight = forms.ChoiceField(
        choices=UserSettings.FONT_WEIGHT_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'font-weight-choices'}),
        label='Жирность шрифта',
        required=True
    )

    class Meta:
        model = UserSettings
        fields = ['font_size', 'font_family', 'font_weight']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields['font_size'].initial = self.instance.font_size
            self.fields['font_family'].initial = self.instance.font_family
            self.fields['font_weight'].initial = self.instance.font_weight


class BookmarkForm(forms.ModelForm):
    class Meta:
        model = Bookmark
        fields = ['chapter', 'page_number', 'note']
        widgets = {
            'note': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Ваша заметка к закладке...',
                'class': 'form-control'
            }),
            'chapter': forms.Select(attrs={'class': 'form-control'}),
            'page_number': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Номер страницы'
            })
        }
        labels = {
            'chapter': 'Глава',
            'page_number': 'Страница',
            'note': 'Заметка'
        }


class UserBookForm(forms.ModelForm):
    class Meta:
        model = UserBook
        fields = ['status', 'rating', 'review']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'review': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Ваши впечатления о книге...',
                'class': 'form-control'
            }),
        }
        labels = {
            'status': 'Статус',
            'rating': 'Оценка',
            'review': 'Рецензия',
        }
