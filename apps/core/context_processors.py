from django.utils import timezone

from .views import APP_VERSION, WHATS_NEW


def is_christmas_season(day):
    return (day.month == 12 and day.day >= 15) or (day.month == 1 and day.day <= 6)


def app_version(request):
    latest_release = WHATS_NEW[0] if WHATS_NEW else None
    return {
        "APP_VERSION": APP_VERSION,
        "LATEST_RELEASE": latest_release,
        "CHRISTMAS_SEASON": is_christmas_season(timezone.localdate()),
    }
