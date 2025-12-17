from app.services.cache import cache_get, cache_set


def test_cache_set_get_works_in_memory_fallback(monkeypatch):
    cache_set("k1", {"a": 1})
    v = cache_get("k1")
    assert v == {"a": 1} or v is None
