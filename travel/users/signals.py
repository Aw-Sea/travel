from django.db.models.signals import post_save
from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from notifications.signals import notify
from .models import Message
from blog.models import Post, Comment

@receiver(post_save, sender=Message)
def send_message_notification(sender, instance, created, **kwargs):
    if created:
        notify.send(
            instance.sender.user,  # Отправитель уведомления
            recipient=instance.recipient.user,  # Получатель уведомления
            verb=f'Вы получили новое сообщение от {instance.sender.user.username}: {instance.subject}',
            description=instance.body,
            target=instance,  # Объект, связанный с уведомлением
        )

@receiver(m2m_changed, sender=Post.likes.through)
def send_like_notification(sender, instance, action, reverse, model, pk_set, **kwargs):
    if action == 'post_add':
        for user_id in pk_set:
            user = model.objects.get(pk=user_id)
            notify.send(
                user,  # Отправитель уведомления
                recipient=instance.owner.user,  # Получатель уведомления
                verb=f'{user.username} поставил лайк на ваш пост: {instance.title}',
                target=instance,  # Объект, связанный с уведомлением
            )

@receiver(post_save, sender=Comment)
def send_comment_notification(sender, instance, created, **kwargs):
    if created:
        notify.send(
            instance.owner.user,  # Отправитель уведомления
            recipient=instance.post.owner.user,  # Получатель уведомления
            verb=f'{instance.owner.user.username} оставил комментарий к вашему посту: {instance.post.title}',
            description=instance.text,
            target=instance.post,  # Объект, связанный с уведомлением
        )