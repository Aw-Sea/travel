# 🌍 Traveler — Сообщество путешественников

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/Django-4.2-green.svg)](https://djangoproject.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-13+-blue.svg)](https://postgresql.org)
[![Pillow](https://img.shields.io/badge/Pillow-11.3-red.svg)](https://python-pillow.org)

Платформа для создания и продвижения туристических блогов с системой рекомендаций и социальными функциями.

## ✨ Возможности

### 🎯 Основной функционал
- **Публикация постов** с Rich-редактором
- **Лента подписок** и персонализированные рекомендации
- **Социальное взаимодействие**: лайки, комментарии, закладки
- **Система уведомлений** (django-notifications-hq)
- **Гибкие модели данных** (django-model-utils)

### 🎨 Пользовательский опыт
- **Обработка изображений** (Pillow)
- **Работа с временными зонами** (pytz, tzdata)
- **Русская локализация** (pytils)
- **Расширенная работа с JSON** (jsonfield)

### ⚙️ Администрирование
- Модерация контента
- Управление пользователями
- Гибкая система подстановки моделей (swapper)

## 🛠 Технологический стек

### Backend
- **Python 3.9+**
- **Django 4.2.23**
- **PostgreSQL** (через psycopg2-binary)
- **Django Model Utils 5.0.0**
- **Django Notifications HQ 1.8.3**

### Вспомогательные библиотеки
- **Pillow 11.3.0** - обработка изображений
- **Pytils 0.4.4** - русская локализация
- **JSONField 3.1.0** - работа с JSON данными
- **Swapper 1.4.0** - гибкая подстановка моделей

## 🚀 Установка и запуск

### Предварительные требования
- Python 3.9+
- PostgreSQL 13+
- Virtualenv

### 1. Клонирование репозитория
```bash
git clone <your-repo-url>
cd traveler-blog