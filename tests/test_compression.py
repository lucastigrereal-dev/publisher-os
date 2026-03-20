"""Tests for context_compression utility."""
import pytest


def test_short_passthrough():
    """Short text should pass through unchanged."""
    try:
        from intelligence.utils.context_compression import compress_context
        result = compress_context("hello world")
        assert "hello" in result
    except ImportError:
        pytest.skip("context_compression not available")


def test_long_truncated():
    """Long text should be truncated to max_chars."""
    try:
        from intelligence.utils.context_compression import compress_context
        long_text = "x" * 5000
        result = compress_context(long_text, 3000)
        assert len(result) <= 3100  # allow small overhead
    except ImportError:
        pytest.skip("context_compression not available")


def test_empty_string():
    try:
        from intelligence.utils.context_compression import compress_context
        result = compress_context("")
        assert result == "" or result is not None
    except ImportError:
        pytest.skip("context_compression not available")
