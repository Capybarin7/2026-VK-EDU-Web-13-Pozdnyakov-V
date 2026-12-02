from datetime import timedelta
from django.utils import timezone
from django.core.cache import cache
from django.db.models import Count, Q
from celery import shared_task
from .models import Tag, Profile
import requests
from django.conf import settings
from django.core.mail import send_mail

POPULAR_TAGS_CACHE_KEY = 'popular_tags'
BEST_USERS_CACHE_KEY = 'best_users'

@shared_task
def update_popular_tags():
    three_months_ago = timezone.now() - timedelta(days=90)
    tags = list(Tag.objects.annotate(
            questions_count=Count(
                'question',
                filter=Q(question__createdAt__gte=three_months_ago),
                distinct=True
            )
        ).filter(questions_count__gt=0).order_by('-questions_count')[:10])
    cache.set(POPULAR_TAGS_CACHE_KEY, tags, timeout=60 * 15)
    return f"Updated {len(tags)} popular tags"

@shared_task
def update_best_users():
    one_week_ago = timezone.now() - timedelta(days=7)
    users = list(Profile.objects.select_related('user').annotate(
            total_likes=(
                Count('question__question_like', filter=Q(question__createdAt__gte=one_week_ago), distinct=True) +
                Count('answer__answer_like', filter=Q(answer__createdAt__gte=one_week_ago), distinct=True)
            )
        ).order_by('-total_likes')[:10])
    cache.set(BEST_USERS_CACHE_KEY, users, timeout=60 * 15)
    return f"Updated {len(users)} best users"

@shared_task
def publish_new_answer(question_id, answer_data):
    url = f"{settings.CENTRIFUGO_URL}/api/publish"
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": settings.CENTRIFUGO_API_KEY,
    }
    payload = {
        "channel": f"questions:{question_id}",
        "data": answer_data,
    }
    response = requests.post(url, json=payload, headers=headers, timeout=5)
    response.raise_for_status()
    return f"Published answer to questions:{question_id}"

@shared_task
def send_new_answer_email(recipient_email, question_title, question_url, answer_author):
    if not recipient_email:
        return "No recipient email provided"
    subject = f"New answer to your question: {question_title}"
    message = (
        f"Hello!\n\n"
        f"User {answer_author} posted a new answer to your question \"{question_title}\".\n"
        f"View the answer here: {question_url}\n\n"
        f"Best regards,\n"
        f"AskPPL Team"
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )
    return f"Email sent to {recipient_email}"

