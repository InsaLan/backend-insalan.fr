from apscheduler.schedulers.background import BackgroundScheduler # type: ignore[import-untyped]
from apscheduler.schedulers import SchedulerAlreadyRunningError # type: ignore[import-untyped]
from django.conf import settings
scheduler = BackgroundScheduler(timezone=settings.TIME_ZONE)

def start() -> None:
    try:
        scheduler.start()
    except SchedulerAlreadyRunningError:
        pass
