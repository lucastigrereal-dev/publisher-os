"""Tests for resilient_tool decorator."""
import pytest
from intelligence.tools.resilience import resilient_tool


def test_decorator_basic():
    @resilient_tool(max_attempts=2)
    def dummy():
        return "ok"
    assert dummy() == "ok"


def test_decorator_with_args():
    @resilient_tool(max_attempts=2)
    def add(a, b):
        return a + b
    assert add(2, 3) == 5


def test_fallback_on_failure():
    def fb(*a, **k):
        return "fallback"

    @resilient_tool(fallback_fn=fb, max_attempts=1)
    def failing():
        raise ValueError("fail")

    assert failing() == "fallback"


def test_fallback_receives_args():
    received = []

    def fb(*a, **k):
        received.extend(a)
        return "fb"

    @resilient_tool(fallback_fn=fb, max_attempts=1)
    def failing(x, y):
        raise ValueError("fail")

    result = failing("hello", "world")
    assert result == "fb"
    assert "hello" in received


def test_retries_before_fallback():
    call_count = [0]

    def fb(*a, **k):
        return "fallback"

    @resilient_tool(fallback_fn=fb, max_attempts=3, min_wait=0, max_wait=0)
    def flaky():
        call_count[0] += 1
        raise ValueError("fail")

    result = flaky()
    assert result == "fallback"
    assert call_count[0] == 3  # attempted max_attempts times


def test_no_fallback_returns_error_string():
    @resilient_tool(max_attempts=1, min_wait=0, max_wait=0)
    def failing():
        raise ValueError("boom")

    result = failing()
    assert "Error" in result or "error" in result.lower()


def test_preserves_function_name():
    @resilient_tool(max_attempts=1)
    def my_func():
        return "ok"

    assert my_func.__name__ == "my_func"


def test_preserves_docstring():
    @resilient_tool(max_attempts=1)
    def documented():
        """This is documented."""
        return "ok"

    assert "documented" in documented.__doc__
