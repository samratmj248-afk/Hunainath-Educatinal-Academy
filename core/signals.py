"""
Django Signals for Shree Hunainath Educational Academy.
Broadcasting web push notifications with audible chime sound to all subscribed devices
whenever updates or additions occur from the admin dashboard.
"""

import os
import threading
import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import (
    Notice,
    BlogPost,
    ExamRoutine,
    ExamResult,
    AdmissionApplication,
    GalleryItem,
    Testimonial,
    SchoolProfile,
    BroadcastNotification,
)

logger = logging.getLogger(__name__)


def async_push_dispatch(title, body, url="/"):
    """
    Dispatch web push notifications immediately.
    On Vercel serverless, run synchronously so the container does not freeze
    and terminate the background thread before delivery completes.
    """
    def _target():
        try:
            from .views import send_web_push_notification
            count = send_web_push_notification(title=title, body=body, url=url)
            logger.info(f"[Signals WebPush] Broadcast '{title}' delivered to {count} device(s).")
        except Exception as exc:
            logger.error(f"[Signals WebPush Error] Failed to broadcast '{title}': {exc}")

    if os.getenv("VERCEL"):
        _target()
    else:
        t = threading.Thread(target=_target, daemon=True)
        t.start()


@receiver(post_save, sender=Notice)
def on_notice_saved(sender, instance, created, **kwargs):
    if not instance.is_active:
        return
    url = f"/notices/{instance.slug}/" if instance.slug else "/notices/"
    action = "New Notice Published" if created else "Notice Updated"
    title = f"📢 {action}: {instance.title}"
    body = (instance.content[:130] + "...") if instance.content and len(instance.content) > 130 else (instance.content or "Tap to view notice details.")
    async_push_dispatch(title, body, url)


@receiver(post_save, sender=BlogPost)
def on_blog_post_saved(sender, instance, created, **kwargs):
    if not instance.is_published:
        return
    url = f"/blog/{instance.slug}/" if instance.slug else "/blog/"
    action = "New School Blog" if created else "Blog Updated"
    title = f"📰 {action}: {instance.title}"
    body = (instance.summary[:130] + "...") if instance.summary and len(instance.summary) > 130 else (instance.summary or "Tap to read latest news and insights.")
    async_push_dispatch(title, body, url)


@receiver(post_save, sender=ExamRoutine)
def on_exam_routine_saved(sender, instance, created, **kwargs):
    if not instance.is_active:
        return
    url = "/academics/routines/"
    action = "New Exam Routine" if created else "Exam Routine Updated"
    title = f"📅 {action}: {instance.title}"
    body = f"Exam timetable for {instance.grade} ({instance.get_exam_term_display()}). Tap to view/download."
    async_push_dispatch(title, body, url)


@receiver(post_save, sender=ExamResult)
def on_exam_result_saved(sender, instance, created, **kwargs):
    if not instance.is_published:
        return
    url = "/academics/results/"
    title = f"🎓 Exam Result Published: {instance.student_name}"
    body = f"Result published for Grade {instance.grade} ({instance.get_exam_term_display()}). Check grade & marks."
    async_push_dispatch(title, body, url)


@receiver(post_save, sender=AdmissionApplication)
def on_admission_saved(sender, instance, created, **kwargs):
    # Only notify on status change or submission
    url = "/admissions/"
    if created:
        title = f"📝 New Admission Application: {instance.student_name}"
        body = f"New admission received for {instance.grade_applying_for}. Reference ID: {instance.reference_id}"
    else:
        title = f"📝 Application Updated: {instance.student_name}"
        body = f"Admission status is now: {instance.get_status_display()} ({instance.reference_id})"
    async_push_dispatch(title, body, url)


@receiver(post_save, sender=GalleryItem)
def on_gallery_saved(sender, instance, created, **kwargs):
    if not created or not instance.is_featured:
        return
    url = "/gallery/"
    title = f"📸 New Gallery Photo: {instance.title}"
    body = instance.caption[:130] if instance.caption else "New moment captured at Hunainath Educational Academy."
    async_push_dispatch(title, body, url)
