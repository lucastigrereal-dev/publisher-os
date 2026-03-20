"""Publisher OS — Repost Scheduler: agenda conteudo adaptado no editorial_calendar."""
import os
import json
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

DB_HOST = "supabase-db"
DB_PORT = 5432
DB_USER = "postgres"
DB_PASS = os.environ.get("SUPABASE_DB_PASSWORD", "postgres")


class Scheduler:
    def schedule(self, adapted_content: dict, platforms: list = None) -> dict:
        """Cria entries no editorial_calendar."""
        if platforms is None:
            platforms = ["instagram"]

        try:
            import psycopg2
            conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS, dbname="postgres")
            cur = conn.cursor()

            scheduled = []
            base_date = datetime.utcnow() + timedelta(days=1)

            for i, platform in enumerate(platforms):
                sched_time = base_date + timedelta(hours=i * 3)
                cur.execute(
                    """INSERT INTO editorial_calendar (date, platform, topic, status, notes, scheduled_time)
                       VALUES (%s, %s, %s, 'waiting_approval', %s, %s) RETURNING id""",
                    (sched_time.date(), platform,
                     adapted_content.get("topic", ""),
                     json.dumps(adapted_content, ensure_ascii=False, default=str)[:2000],
                     sched_time)
                )
                row_id = cur.fetchone()[0]
                scheduled.append({"id": str(row_id), "platform": platform, "scheduled": sched_time.isoformat()})

            conn.commit()
            cur.close()
            conn.close()
            return {"status": "success", "scheduled": scheduled}
        except Exception as e:
            logger.error(f"Scheduler error: {e}")
            return {"status": "error", "message": str(e)[:300]}
