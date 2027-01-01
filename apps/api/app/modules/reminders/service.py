"""Reminder scheduling. The worker calls these; they are plain functions so tests can too."""

import logging
import smtplib
from datetime import UTC, date, datetime, timedelta
from email.message import EmailMessage
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.modules.identity.models import AppUser, ConsentRecord
from app.modules.reminders.models import Notification, Reminder

log = logging.getLogger("masar.reminders")

TEMPLATES = {
    "en": (
        "Reminder: {title} is due on {due}",
        "Hello,\n\n“{title}” is due on {due}.\n\nThis reminder was set by you on Masar. "
        "Masar is an independent platform, not a government website.\n",
    ),
    "ar": (
        "تذكير: موعد «{title}» في {due}",
        "مرحباً،\n\nموعد «{title}» في {due}.\n\nأنت من أنشأ هذا التذكير على منصة مسار. "
        "مسار منصة مستقلة وليست موقعاً حكومياً.\n",
    ),
}


async def _has_email_consent(session: AsyncSession, user_id: object) -> bool:
    latest = await session.scalar(
        select(ConsentRecord)
        .where(ConsentRecord.user_id == user_id, ConsentRecord.purpose == "reminder_emails")
        .order_by(ConsentRecord.created_at.desc())
        .limit(1)
    )
    return bool(latest and latest.granted)


async def enqueue_due(session: AsyncSession, today: date) -> int:
    """Create one notification per reminder whose window has opened. Safe to run repeatedly."""
    rows = await session.scalars(
        select(Reminder)
        .where(Reminder.due_on >= today)
        .where((Reminder.sent_for_due_on.is_(None)) | (Reminder.sent_for_due_on != Reminder.due_on))
        .with_for_update(skip_locked=True)
    )
    created = 0
    for r in rows:
        if r.due_on - timedelta(days=r.remind_days_before) > today:
            continue
        if not await _has_email_consent(session, r.user_id):
            continue
        subject, body = TEMPLATES[r.locale]
        session.add(
            Notification(
                user_id=r.user_id,
                reminder_id=r.id,
                subject=subject.format(title=r.title, due=r.due_on.isoformat()),
                body=body.format(title=r.title, due=r.due_on.isoformat()),
            )
        )
        r.sent_for_due_on = r.due_on
        created += 1
    await session.commit()
    return created


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class ConsoleMailer:
    def send(self, to: str, subject: str, body: str) -> None:
        log.info("email (console)", extra={"fields": {"subject": subject}})


class SmtpMailer:
    def send(self, to: str, subject: str, body: str) -> None:
        s = get_settings()
        msg = EmailMessage()
        msg["From"] = s.mail_from
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=15) as smtp:
            smtp.starttls()
            if s.smtp_user:
                smtp.login(s.smtp_user, s.smtp_password)
            smtp.send_message(msg)


def default_mailer() -> Mailer:
    return SmtpMailer() if get_settings().smtp_host else ConsoleMailer()


async def send_pending(session: AsyncSession, mailer: Mailer, limit: int = 50) -> int:
    rows = list(
        await session.scalars(
            select(Notification)
            .where(Notification.status == "pending", Notification.attempts < 5)
            .order_by(Notification.created_at)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
    )
    sent = 0
    for n in rows:
        user = await session.get(AppUser, n.user_id)
        n.attempts += 1
        if user is None or not user.email:
            n.status = "failed"
            continue
        try:
            mailer.send(user.email, n.subject, n.body)
        except (OSError, smtplib.SMTPException):
            log.warning("email send failed", extra={"fields": {"notification": str(n.id)}})
            if n.attempts >= 5:
                n.status = "failed"
            continue
        n.status = "sent"
        n.sent_at = datetime.now(UTC)
        sent += 1
    await session.commit()
    return sent
