"""Scheduler adaptado ao Publisher OS atual."""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

SAO_PAULO_TZ = pytz.timezone("America/Sao_Paulo")

logger = logging.getLogger(__name__)


class PublisherScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler(timezone=SAO_PAULO_TZ)

    def setup_jobs(self):
        self.scheduler.add_job(
            self._run_daily_briefing,
            CronTrigger(hour=6, minute=0, timezone=SAO_PAULO_TZ),
            id="daily_briefing",
            replace_existing=True,
            misfire_grace_time=300,
        )
        self.scheduler.add_job(
            self._run_weekly_wrap,
            CronTrigger(day_of_week="mon", hour=5, minute=50, timezone=SAO_PAULO_TZ),
            id="weekly_wrap",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self._run_editorial_calendar,
            CronTrigger(day=1, hour=5, minute=30, timezone=SAO_PAULO_TZ),
            id="monthly_editorial_calendar",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self._run_performance_loop_stub,
            CronTrigger(hour=10, minute=0, timezone=SAO_PAULO_TZ),
            id="performance_loop_stub",
            replace_existing=True,
        )
        logger.info("PublisherScheduler configurado")

    async def _run_daily_briefing(self):
        try:
            from skills.strategy.daily_briefing import DailyBriefing

            result = await asyncio.to_thread(DailyBriefing().generate)
            logger.info(
                "Daily briefing gerado: %s", str(result.get("generated_at", ""))
            )
        except Exception as exc:
            logger.error("Erro no daily briefing: %s", exc)

    async def _run_weekly_wrap(self):
        try:
            from skills.strategy.weekly_wrap import WeeklyWrap

            result = await asyncio.to_thread(WeeklyWrap().generate)
            logger.info(
                "Weekly wrap gerado: semana %s", str(result.get("week_number", ""))
            )
        except Exception as exc:
            logger.error("Erro no weekly wrap: %s", exc)

    async def _run_editorial_calendar(self):
        try:
            from skills.strategy.calendario_editorial import CalendarioEditorial

            result = await asyncio.to_thread(CalendarioEditorial().run)
            logger.info(
                "Calendario editorial gerado: success=%s",
                str(result.get("success", False)),
            )
        except Exception as exc:
            logger.error("Erro no calendario editorial: %s", exc)

    async def _run_performance_loop_stub(self):
        logger.info(
            "Performance loop agendado, mas ainda nao integrado ao schema/runtime atual"
        )

    def start(self):
        logger.info("Iniciando PublisherScheduler...")
        self.scheduler.start()

    def stop(self):
        logger.info("Parando PublisherScheduler...")
        self.scheduler.shutdown(wait=False)


def init_scheduler() -> PublisherScheduler:
    scheduler = PublisherScheduler()
    scheduler.setup_jobs()
    scheduler.start()
    return scheduler
