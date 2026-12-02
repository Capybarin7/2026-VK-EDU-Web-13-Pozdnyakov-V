from django.core.cache import cache
from .tasks import POPULAR_TAGS_CACHE_KEY, BEST_USERS_CACHE_KEY, update_popular_tags, update_best_users

def sidebar_data(request):
    popular_tags = cache.get(POPULAR_TAGS_CACHE_KEY)
    best_users = cache.get(BEST_USERS_CACHE_KEY)
    if popular_tags is None:
        update_popular_tags()
        popular_tags = cache.get(POPULAR_TAGS_CACHE_KEY)
    if best_users is None:
        update_best_users()
        best_users = cache.get(BEST_USERS_CACHE_KEY)
    return {
        'popular_tags': popular_tags,
        'best_users': best_users,
    }
