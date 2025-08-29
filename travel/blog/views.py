from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from .models import Post, Tag, Category
from django.contrib import messages
from django.http import HttpResponseRedirect
from users.models import Profile
from .forms import PostForm, CommentForm
from .utils import searchPosts
from users.utils import paginateObjects
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from .models import LegalPage, SupportRequest
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET
from .models import UserActivity
@login_required
def createPost(request):
    profile = request.user.profile
    form = PostForm()

    if request.method == 'POST':
        tags = request.POST.getlist('tags')
        newtags = request.POST.get('newtags', '').replace(',', " ").split()
        form = PostForm(request.POST)

        if form.is_valid():
            post = form.save(commit=False)  # Не сохраняем сразу, чтобы установить owner
            post.owner = profile
            post.content = request.POST.get('content', '')  # Сохраняем HTML-контент
            post.save()

            # Добавляем теги
            for tag in tags + newtags:
                tag, created = Tag.objects.get_or_create(name=tag.strip())
                post.tags.add(tag)

            return redirect("blog:my-blog")
        else:
            print(form.errors)  # Выводим ошибки валидации в консоль
            context = {'form': form, 'errors': form.errors}  # Передаем ошибки в контекст
            return render(request, "blog/post_form.html", context)

    context = {'form': form}
    return render(request, "blog/post_form.html", context)

@login_required
def userBlog(request, username):
    profile = Profile.objects.get(username=username)
    posts = profile.post_set.all()
    tags, categories = get_tags_categories(posts)
    custom_range, posts = paginateObjects(request, posts, 3)

    context = {'profile': profile, 'posts': posts,
               'tags': tags, 'categories': categories,
               'custom_range': custom_range}

    return render(request, "blog/user-blog.html", context)


@login_required
def post(request, post_slug):
    post = Post.objects.get(slug=post_slug)
    profile = request.user.profile
    comments = post.comments.all()  # Получаем все комментарии, включая непроверенные
    form = CommentForm()

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.owner = request.user.profile
            comment.save()
            messages.success(request, 'Ваш комментарий успешно добавлен')
            return redirect('blog:post', post_slug=post.slug)

    if request.user.is_authenticated:
        UserActivity.objects.create(user=request.user, post=post, activity_type='view')

    return render(request, 'blog/single-post.html',
                  {'post': post, 'profile': profile,
                   'comments': comments, 'form': form})


def get_tags_categories(posts):
    categories = set()
    tags = set()
    for post in posts:
        categories.add(post.category)
        for tag in post.tags.all():
            tags.add(tag)
    return tags, categories


@login_required
def myBlog(request):
    profile = request.user.profile
    posts = profile.post_set.all()
    tags, categories = get_tags_categories(posts)

    custom_range, posts = paginateObjects(request, posts, 3)
    context = {'profile': profile, 'posts': posts,
               'custom_range': custom_range, 'tags': tags,
               'cat-egories': categories}
    return render(request, 'blog/my-blog.html', context)


@login_required
def updatePost(request, pk):
    profile = request.user.profile
    post = profile.post_set.get(id=pk)
    form = PostForm(instance=post)

    if request.method == 'POST':
        newtags = request.POST.get('newtags').replace(',', " ").split()

        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save()
            for tag in newtags:
                tag, created = Tag.objects.get_or_create(name=tag)
                post.tags.add(tag)

            return redirect('blog:my-blog')

    context = {'form': form, 'post': post}
    return render(request, "blog/post_form.html", context)


@login_required
def deletePost(request, pk):
    profile = request.user.profile
    post = profile.post_set.get(id=pk)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:my-blog')
    context = {'object': post}
    return render(request, 'delete_template.html', context)


@login_required
def like_post(request, post_id):
    if request.method == "POST":
        post = get_object_or_404(Post, pk=post_id)
        if not post.likes.filter(id=request.user.id).exists():
            post.likes.add(request.user)
            post.save()
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        else:
            post.likes.remove(request.user)
            post.save()
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


@login_required
def bookmark_post(request, post_id):
    if request.method == "POST":
        post = get_object_or_404(Post, pk=post_id)
        if not post.bookmarks.filter(id=request.user.id).exists():
            post.bookmarks.add(request.user)
            post.save()
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        else:
            post.bookmarks.remove(request.user)
            post.save()
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


@login_required
def friends(request):
    profile = request.user.profile
    posts = Post.objects.filter(
        owner__in=profile.follows.all()
    )

    tags, categories = get_tags_categories(posts)
    posts, search_query = searchPosts(request)
    custom_range, posts = paginateObjects(request, posts, 3)
    context = {'profile': profile, 'posts': posts,
               'search_query': search_query,
               'custom_range': custom_range,
               'tags': tags, 'categories': categories}
    return render(request, 'blog/post_list.html', context)


@login_required
def bookmarks_view(request):
    user = request.user
    bookmarked_posts = user.bookmarked_posts.all()
    return render(request, 'blog/bookmarks.html', {'bookmarked_posts': bookmarked_posts})


@login_required
def posts_by_category(request, category_slug):
    profile = request.user.profile
    category = get_object_or_404(Category, slug=category_slug)
    posts = Post.objects.filter(category__slug__contains=category_slug)
    tags, categories = get_tags_categories(posts)

    custom_range, posts = paginateObjects(request, posts, 3)
    context = {'profile': profile, 'posts': posts,
               'custom_range': custom_range, 'tags': tags,
               'category': category, 'categories': categories}
    return render(request, "blog/post_list.html", context)


@login_required
def posts_by_tag(request, tag_slug):
    profile = request.user.profile
    tag = get_object_or_404(Tag, slug=tag_slug)
    posts = Post.objects.filter(tags__in=[tag])
    tags, categories = get_tags_categories(posts)

    custom_range, posts = paginateObjects(request, posts, 3)
    context = {'profile': profile, 'posts': posts,
               'custom_range': custom_range, 'tags': tags,
               'tag': tag, 'categories': categories}
    return render(request, "blog/post_list.html", context)





def search(request):
    query = request.GET.get('q', '')

    # Поиск по пользователям
    profiles = Profile.objects.filter(name__icontains=query)

    # Поиск по постам
    posts = Post.objects.filter(title__icontains=query) | Post.objects.filter(text__icontains=query)

    # Объединяем результаты
    results = {
        'profiles': profiles,
        'posts': posts,
    }

    return render(request, 'blog/search_results.html', {'query': query, 'results': results})


    # загрузка изображений
@csrf_exempt
def upload_image(request):
    if request.method == 'POST':
        image = request.FILES['file']
        image_name = default_storage.save(image.name, ContentFile(image.read()))
        image_url = default_storage.url(image_name)
        return JsonResponse({'link': image_url})
    return JsonResponse({'error': 'Invalid request'}, status=400)





  # фильр для постов друзей-
def filter_posts(request):
    category_id = request.GET.get('category')
    tag_id = request.GET.get('tag')
    posts = Post.objects.all()
    if category_id:
        posts = posts.filter(category_id=category_id)
    if tag_id:
        posts = posts.filter(tags__id=tag_id)
    categories = Category.objects.all()
    tags = Tag.objects.all()
    context = {
        'posts': posts,
        'categories': categories,
        'tags': tags,
        'selected_category': category_id,
        'selected_tag': tag_id,
    }
    return render(request, 'blog/post_list.html', context)

  # фильр для рекомендации
@login_required
def recommended_posts(request):

    if not request.user.is_authenticated:
        return render(request, 'user/login_register.html', status=401)

    user_activity = UserActivity.objects.filter(user=request.user).values('post__tags').annotate(count=Count('post__tags')).order_by('-count')
    top_tags = [activity['post__tags'] for activity in user_activity]
    recommended_posts = Post.objects.filter(tags__in=top_tags).distinct()
    context = {'recommended_posts': recommended_posts}

    return render(request, 'blog/recommended_posts.html', context)

# для ссылок футера
def legal_page_view(request, slug):
    page = get_object_or_404(LegalPage, slug=slug)
    return render(request, 'blog/legal_page.html', {'page': page})

@csrf_protect
def support_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        # Сохранение данных в базу данных
        SupportRequest.objects.create(name=name, email=email, message=message)
        return render(request, 'blog/support_success.html')
    return render(request, 'blog/support.html')

# поиск тегов
@require_GET
def search_tags(request):
    query = request.GET.get('query', '')
    tags = Tag.objects.filter(name__icontains=query).values_list('name', flat=True)
    return JsonResponse(list(tags), safe=False)