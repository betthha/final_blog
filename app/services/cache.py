import json
import redis
from app.config import settings

def _client():
    try:
        return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
    except Exception:
        return None

def cache_get(key: str):
    r = _client()
    if not r:
        return None
    try:
        raw = r.get(key)
        return json.loads(raw) if raw else None
    except Exception:
        return None

def cache_set(key: str, value, ttl_seconds: int = 60):
    r = _client()
    if not r:
        return
    try:
        r.setex(key, ttl_seconds, json.dumps(value, ensure_ascii=False))
    except Exception:
        return
