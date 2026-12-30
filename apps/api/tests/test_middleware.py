from app.core.middleware import FixedWindowRateLimiter


def test_fixed_window_rate_limiter_removes_keys_with_expired_hits() -> None:
    limiter = FixedWindowRateLimiter(limit=2, window_seconds=60)

    assert limiter.check("expired", now=0).allowed
    assert limiter.check("active", now=1).allowed
    assert limiter.check("active", now=61).allowed

    assert "expired" not in limiter._hits
    assert "active" in limiter._hits


def test_fixed_window_rate_limiter_keeps_limited_key_after_sweep() -> None:
    limiter = FixedWindowRateLimiter(limit=2, window_seconds=60)

    assert limiter.check("other", now=5).allowed
    assert limiter.check("client", now=10).allowed
    assert limiter.check("client", now=11).allowed

    blocked = limiter.check("client", now=66)

    assert not blocked.allowed
    assert blocked.retry_after_seconds == 4
    assert "client" in limiter._hits
    assert "other" not in limiter._hits


def test_fixed_window_rate_limiter_sweeps_at_most_once_per_window() -> None:
    limiter = FixedWindowRateLimiter(limit=10, window_seconds=60)

    assert limiter.check("seed", now=0).allowed
    assert limiter.check("first", now=50).allowed
    assert limiter.check("trigger", now=100).allowed
    assert "first" in limiter._hits

    assert limiter.check("third", now=110).allowed
    assert "first" in limiter._hits

    assert limiter.check("fourth", now=160).allowed
    assert "first" not in limiter._hits
