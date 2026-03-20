import pytest
from core.state_machine.job_states import JobStateMachine, StepStateMachine


def test_job_happy_path():
    sm = JobStateMachine("test-happy")
    assert sm.current_state.id == "drafted"
    sm.enqueue()
    assert sm.current_state.id == "queued"
    sm.start()
    assert sm.current_state.id == "running"
    sm.submit_review()
    assert sm.current_state.id == "awaiting_review"
    sm.approve_review()
    assert sm.current_state.id == "awaiting_approval"
    sm.approve()
    sm.schedule()
    sm.publish()
    assert sm.current_state.id == "published"


def test_job_rejection_loop():
    sm = JobStateMachine("test-reject")
    sm.enqueue()
    sm.start()
    sm.submit_review()
    sm.reject_review()
    assert sm.current_state.id == "running"


def test_job_failure_and_retry():
    sm = JobStateMachine("test-fail")
    sm.enqueue()
    sm.start()
    sm.fail()
    assert sm.current_state.id == "failed"
    sm.retry()
    assert sm.current_state.id == "queued"


def test_job_archive():
    sm = JobStateMachine("test-archive")
    sm.enqueue()
    sm.start()
    sm.fail()
    sm.archive()
    assert sm.current_state.id == "archived"


def test_step_machine():
    step = StepStateMachine("step-1")
    step.start()
    assert step.current_state.id == "running"
    step.complete()
    assert step.current_state.id == "completed"


def test_step_retry():
    step = StepStateMachine("step-retry")
    step.start()
    step.do_retry()
    assert step.current_state.id == "retrying"
    assert step.retry_count == 1


def test_step_skip():
    step = StepStateMachine("step-skip")
    step.skip()
    assert step.current_state.id == "skipped"
