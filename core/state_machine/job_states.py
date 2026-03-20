from statemachine import StateMachine, State
from statemachine.exceptions import TransitionNotAllowed
import logging
import json
import redis
from datetime import datetime

logger = logging.getLogger(__name__)
r = redis.Redis(host="redis", port=6379, decode_responses=True)

class JobStateMachine(StateMachine):
    """State machine formal para jobs do JARVIS. Elimina status freestyle."""

    drafted          = State(initial=True)
    queued           = State()
    running          = State()
    blocked          = State()
    awaiting_review  = State()
    awaiting_approval = State()
    approved         = State()
    scheduled        = State()
    published        = State(final=True)
    failed           = State()
    archived         = State(final=True)

    enqueue     = drafted.to(queued)
    start       = queued.to(running)
    block       = running.to(blocked)
    unblock     = blocked.to(running)
    submit_review = running.to(awaiting_review)
    approve_review = awaiting_review.to(awaiting_approval)
    reject_review  = awaiting_review.to(running)
    approve     = awaiting_approval.to(approved)
    reject      = awaiting_approval.to(awaiting_review)
    schedule    = approved.to(scheduled)
    publish     = scheduled.to(published)
    fail        = (
        queued.to(failed) | running.to(failed) | blocked.to(failed)
        | awaiting_review.to(failed) | awaiting_approval.to(failed)
        | scheduled.to(failed)
    )
    retry       = failed.to(queued)
    archive     = failed.to(archived)

    def __init__(self, job_id: str):
        self.job_id = job_id
        super().__init__()

    def on_enter_state(self, target, event):
        logger.info(f"[JOB:{self.job_id}] → {target.id} (via {event})")
        r.hset(f"job:{self.job_id}", "status", target.id)
        r.hset(f"job:{self.job_id}", f"ts_{target.id}", datetime.utcnow().isoformat())
        self._update_supabase(target.id)

    def _update_supabase(self, status: str):
        try:
            import psycopg2
            conn = psycopg2.connect(host="supabase-db", port=5432, user="postgres", password="r3UQy0fpwfIUXYLOFNTT3mD", dbname="postgres")
            cur = conn.cursor()
            cur.execute("UPDATE jobs SET status = %s, updated_at = NOW() WHERE id = %s", (status, self.job_id))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.warning(f"DB update failed for {self.job_id}: {e}")


class StepStateMachine(StateMachine):
    """State machine para steps dentro de um job."""
    pending   = State(initial=True)
    running   = State()
    retrying  = State()
    completed = State(final=True)
    skipped   = State(final=True)
    failed    = State(final=True)

    start    = pending.to(running)
    complete = running.to(completed) | retrying.to(completed)
    do_retry = running.to(retrying)
    skip     = pending.to(skipped) | running.to(skipped)
    fail     = running.to(failed) | retrying.to(failed)

    def __init__(self, step_id: str):
        self.step_id = step_id
        self.retry_count = 0
        super().__init__()

    def on_enter_retrying(self, target, event):
        self.retry_count += 1
        if self.retry_count > 3:
            self.fail()
