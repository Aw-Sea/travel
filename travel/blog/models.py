from django.db import models
from django.contrib.auth.models import User
from users.models import Profile
from pytils.translit import slugify
from django.urls import reverse

class Category(models.Model):
    name = models.CharField('category', max_length=20)
    slug = models.SlugField()
    image = models.ImageField(upload_to='categories/', null=True, blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField('tag', max_length=20)
    slug = models.SlugField()

    def save(self, *args, **kwargs):
        value = self.name
        self.slug = slugify(value)
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['id']
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

    def __str__(self):
        return self.name


class Post(models.Model):
    owner = models.ForeignKey(
        Profile, null=True, blank=True, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    slug = models.SlugField()
    text = models.TextField(max_length=2000)
    category = models.ForeignKey(Category,
                                 on_delete=models.CASCADE)
    tags = models.ManyToManyField(Tag, blank=True)
    published = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User,
                                   related_name='post_likes', blank=True)
    bookmarks = models.ManyToManyField(User, related_name='bookmarked_posts', blank=True)

    def get_unique_slug(self):
        slug = slugify(self.title)
        unique_slug = slug
        num = 1
        while Post.objects.filter(slug=unique_slug).exists():
            unique_slug = f"{slug}{num}"
            num += 1
        return unique_slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.get_unique_slug()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-published']
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'

    def __str__(self):
        return f'{self.owner} {self.title}'

    def number_of_likes(self):
        if self.likes.count() == 0:
            return ''
        else:
            return self.likes.count()

    def number_of_bookmarks(self):
        if self.bookmarks.count() == 0:
            return ''
        else:
            return self.bookmarks.count()

    @property
    def number_of_comments(self):
        return self.comments.count()

    # для работы уведомлений
    def get_absolute_url(self):
        return reverse('blog:post', kwargs={'post_slug': self.slug})

class Image(models.Model):
    post = models.ForeignKey(Post, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='images/')

    def __str__(self):
        return self.image.name

class Comment(models.Model):
    post = models.ForeignKey(Post,
                             on_delete=models.CASCADE, related_name='comments')
    owner = models.ForeignKey(
        Profile, null=True, blank=True, on_delete=models.CASCADE)
    text = models.TextField()
    published = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ['-published']
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'

    def approve(self):
        self.approved = True
        self.save()

    def __str__(self):
        return self.text
    # для работы уведомлений
    def get_absolute_url(self):
        return reverse('blog:post', kwargs={'post_slug': self.post.slug}) + f'#comment-{self.id}'




# для ссылок футера
class LegalPage(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.title

# для обращений
class SupportRequest(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"


class UserActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    activity_type = models.CharField(max_length=50)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Активность пользователя'
        verbose_name_plural = 'Активности пользователей'

    def __str__(self):
        return f"{self.user.username} - {self.activity_type} - {self.post.title}"