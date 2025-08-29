from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from django.conf import settings
from django.core.mail import send_mail
from .models import Profile, Interest
from .forms import CustomUserCreationForm, ProfileForm, InterestForm, MessageForm
from .utils import paginateObjects, searchProfiles
from django.db.models import Q
from django.db import IntegrityError
from blog.models import Profile, Category, Tag, Post
from .models import Message
from django.shortcuts import render
from django.http import JsonResponse
from notifications.models import Notification
from django.views.decorators.http import require_POST

from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

import random

def landing(request):
    profiles, search_query = searchProfiles(request)
    custom_range, profiles = paginateObjects(request, profiles, 3)

    # Получаем популярные категории и теги
    popular_categories = Category.objects.all()[:4]
    popular_tags = Tag.objects.all()[:10]

    # Получаем пользователей с количеством постов за последний месяц
    one_month_ago = timezone.now() - timedelta(days=30)
    recent_posts = Post.objects.filter(published__gte=one_month_ago)

    # Получаем пользователей с количеством постов за последний месяц
    active_users = Profile.objects.filter(post__in=recent_posts).annotate(
        post_count=Count('post')
    ).order_by('-post_count')[:4]

    # Получаем случайный пост
    random_post = random.choice(Post.objects.all()) if Post.objects.exists() else None

    context = {
        'profiles': profiles,
        'search_query': search_query,
        'custom_range': custom_range,
        'popular_categories': popular_categories,
        'popular_tags': popular_tags,
        'active_users': active_users,
        'random_post': random_post,
    }

    return render(request, 'landing.html', context)

def landingLogin(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request,
                           'Такого пользователя нет в системе')
        user = authenticate(request, username=username,
                            password=password)

        if user is not None:
            login(request, user)
            return redirect(request.GET['next'] if 'next'
                                                   in request.GET else 'account')
        else:
            messages.error(request,
                           'Неверное имя пользователя или пароль')
    return redirect('landing')


def profiles(request):
    profiles, search_query = searchProfiles(request)
    custom_range, profiles = paginateObjects(request,
                                             profiles, 3)
    context = {'profiles': profiles,
               'search_query': search_query,
               'custom_range': custom_range}
    return render(request, 'users/profiles.html', context)


def loginUser(request):
    if request.user.is_authenticated:
        return redirect('profiles')

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request,
                           'Такого пользователя нет в системе')

        user = authenticate(request,
                            username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect(request.GET['next'] if 'next'
                                                   in request.GET else 'account')

        else:
            messages.error(request,
                           'Неверное имя пользователя или пароль')

    return render(request, 'users/login_register.html')


def logoutUser(request):
    logout(request)
    messages.info(request, 'Вы вышли из учетной записи')
    return redirect('login')


def registerUser(request):
    page = 'register'
    form = CustomUserCreationForm()

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()

            # Создаем профиль при регистрации
            profile = Profile.objects.create(user=user)

            # Сохраняем данные в сессию
            request.session['registration_data'] = {
                'name': form.cleaned_data['first_name'],
                'email': form.cleaned_data['email'],
                'username': form.cleaned_data['username'],
            }

            messages.success(request, 'Аккаунт успешно создан!')
            login(request, user)
            return redirect('edit-account')
        else:
            messages.error(request, 'Во время регистрации возникла ошибка')

    context = {'page': page, 'form': form}
    return render(request, 'users/login_register.html', context)


def userProfile(request, username):
    profile = Profile.objects.get(username=username)
    interests = profile.interest_set.all()
    profiles = profile.follows.all()

    custom_range, profiles = paginateObjects(request,
                                             profiles, 3)

    context = {'profile': profile, 'profiles': profiles,
               'interests': interests,
               'custom_range': custom_range}

    return render(request,
                  'users/user-profile.html', context)


@login_required
def profiles_by_interest(request, interest_slug):
    interest = Interest.objects.filter(slug__icontains=interest_slug)
    profiles = Profile.objects.exclude(user=request.user).distinct().filter(
        Q(interest__in=interest))
    context = {'profiles': profiles}

    return render(request, 'users/profiles.html', context)


@login_required
def userAccount(request):
    profile = request.user.profile
    interests = profile.interest_set.all()
    profiles = profile.follows.all()
    custom_range, profiles = paginateObjects(request,
                                             profiles, 3)

    context = {'profile': profile, 'profiles': profiles,
               'interests': interests, 'custom_range': custom_range}
    return render(request, 'users/account.html', context)


@login_required
def editAccount(request):
    profile = request.user.profile
    initial_data = request.session.get('registration_data', {})
    form = ProfileForm(initial=initial_data, instance=profile)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('account')

    context = {'form': form}
    return render(request, 'users/profile_form.html', context)


@login_required
def createInterest(request):
    profile = request.user.profile
    form = InterestForm()

    if request.method == 'POST':
        form = InterestForm(request.POST)
        if form.is_valid():
            interest = form.save(commit=False)
            interest.description = request.POST.get('description')
            interest.profile = profile
            try:
                interest.save()
                messages.success(request, 'Интерес добавлен')
                return redirect('account')
            except IntegrityError:
                form.add_error('name', 'У вас уже есть интерес с таким именем и слагом')

    context = {'form': form}
    return render(request, 'users/interest_form.html', context)


@login_required
def updateInterest(request, interest_slug):
    profile = request.user.profile
    interest = profile.interest_set.get(slug=interest_slug)
    form = InterestForm(instance=interest)

    if request.method == 'POST':
        form = InterestForm(request.POST, instance=interest)
        if form.is_valid():
            form.save()
            messages.success(request,
                             'Интерес успешно обновлен')
            return redirect('account')

    context = {'form': form}
    return render(request,
                  'users/interest_form.html', context)


@login_required
def deleteInterest(request, interest_slug):
    profile = request.user.profile
    interest = profile.interest_set.get(slug=interest_slug)
    if request.method == 'POST':
        interest.delete()
        messages.success(request, 'Интерес успешно удален')
        return redirect('account')

    context = {'object': interest}
    return render(request, 'delete_template.html', context)





@login_required
def inbox(request):
    profile = request.user.profile
    messageRequests = profile.messages.all()
    sentMessages = Message.objects.filter(sender=profile)
    unreadCount = messageRequests.filter(is_read=False).count()

    context = {
        'messageRequests': messageRequests,
        'sentMessages': sentMessages,
        'unreadCount': unreadCount,
    }
    return render(request, 'users/inbox.html', context)

@login_required
def viewMessage(request, pk):
    profile = request.user.profile
    try:
        message = Message.objects.get(id=pk)
        if message.recipient == profile or message.sender == profile:
            if message.is_read is False and message.recipient == profile:
                message.is_read = True
                message.save()
            context = {'message': message}
            return render(request, 'users/message.html', context)
        else:
            return render(request, 'users/message_not_found.html', status=404)
    except Message.DoesNotExist:
        return render(request, 'users/message_not_found.html', status=404)

def createMessage(request, username):
    recipient = Profile.objects.get(username=username)
    form = MessageForm()

    try:
        sender = request.user.profile
    except:
        sender = None

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = sender
            message.recipient = recipient

            if sender:
                message.name = sender.name
                message.email = sender.email
            message.save()

            messages.success(request,
                             'Сообщение успешно отправлено!')
            return redirect('user-profile',
                            username=recipient.username)

    context = {'recipient': recipient, 'form': form}
    return render(request,
                  'users/message_form.html', context)


@login_required
def follow_unfollow(request, username):
    profile = Profile.objects.get(username=username)
    if request.method == 'POST':
        current_user_profile = request.user.profile
        data = request.POST
        action = data.get('follow')
        if action == 'follow':
            current_user_profile.follows.add(profile)
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        elif action == 'unfollow':
            current_user_profile.follows.remove(profile)
        current_user_profile.save()
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))



# уведомления
def notifications(request):
    user = request.user
    notifications = Notification.objects.filter(recipient=user).order_by('-timestamp')
    return render(request, 'users/notifications.html', {'notifications': notifications})

def notifications_unread_count(request):
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(recipient=request.user, unread=True).count()
    else:
        unread_count = 0
    return JsonResponse({'unread_count': unread_count})

@require_POST
def mark_notifications_as_read(request):
    if request.user.is_authenticated:
        Notification.objects.filter(recipient=request.user, unread=True).update(unread=False)
    return JsonResponse({'status': 'success'})