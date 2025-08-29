from django.forms import ModelForm
from django import forms
from .models import Post, Comment, Category, Image



class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'category', 'tags', 'text']
        labels = {
            'title': 'Название',
            'category': 'Категория',
            'tags': 'Теги',
            'text': 'Текст',
        }

    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        empty_label="",
        widget=forms.Select(attrs={'class': 'form-control input-box form-ensurance-header-control'})
    )

    def __init__(self, *args, **kwargs):
        super(PostForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            if name != 'tags':  # Пропускаем поле 'tags', так как оно уже настроено
                field.widget.attrs.update({'class': 'form-control input-box form-ensurance-header-control'})

        self.fields['category'].label = 'Категория'
class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = ['text']

        labels = {
            'text': 'Ваш комментарий'
        }

    def __init__(self, *args, **kwargs):
        super(CommentForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control input-box form-ensurance-header-control'})

class ImageForm(forms.ModelForm):
    class Meta:
        model = Image
        fields = ['image']