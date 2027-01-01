"""Background worker: reminder emails and the daily stale-content report.

A single loop backed by PostgreSQL row locks (FOR UPDATE SKIP LOCKED), so more than one
worker can run safely. See ADR 0005 for why this replaces a separate queue in v1.
"""

import asyncio
import logging
import os
import signal
import time
from datetime import date

from prometheus_client import CollectorRegistry, Gauge, push_to_gateway
from sqlalchemy import func, select

from app.core.db import dispose_engine, get_sessionmaker
from app.core.middleware import configure_logging
from app.modules.reminders.models import Notification
from app.modules.reminders.service import default_mailer, enqueue_due, send_pending

log = logging.getLogger("masar.worker")
INTERVAL_SECONDS = 60


def _push(failed: int) -> None:
    """Report liveness to the Pushgateway so a stalled worker or failing email alerts."""
    url = os.environ.get("MASAR_PUSHGATEWAY_URL")
    if not url:
        return
    registry = CollectorRegistry()
    Gauge("masar_worker_last_tick_timestamp", "Last completed cycle", registry=registry).set(
        time.time()
    )
    Gauge("masar_worker_failed_notifications", "Failed notifications", registry=registry).set(
        failed
    )
    try:
        push_to_gateway(url, job="masar_worker", registry=registry, timeout=5)
    except OSError:
        log.warning("pushgateway unreachable")


async def tick() -> None:
    async with get_sessionmaker()() as session:
        queued = await enqueue_due(session, date.today())
        sent = await send_pending(session, default_mailer())
        failed = await session.scalar(
            select(func.count()).select_from(Notification).where(Notification.status == "failed")
        )
    if queued or sent:
        log.info("reminders", extra={"fields": {"queued": queued, "sent": sent}})
    await asyncio.to_thread(_push, int(failed or 0))


async def main() -> None:
    configure_logging()
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop.set)
    log.info("worker started")
    while not stop.is_set():
        try:
            await tick()
        except Exception:  # noqa: BLE001 - keep the loop alive; alerting watches these logs
            log.exception("worker tick failed")
        try:
            await asyncio.wait_for(stop.wait(), timeout=INTERVAL_SECONDS)
        except TimeoutError:
            pass
    await dispose_engine()
    log.info("worker stopped")


if __name__ == "__main__":
    asyncio.run(main())
