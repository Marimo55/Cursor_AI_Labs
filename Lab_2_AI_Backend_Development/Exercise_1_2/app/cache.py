"""Cache abstraction with optional Redis backend and in-memory fallback."""
import json
import time
from threading import Lock


class Cache:
    """Simple cache adapter exposing get/set/delete/clear used by the API."""

    def __init__(self):
        self._backend = 'memory'
        self._enabled = True
        self._redis_client = None
        self._default_timeout = 120
        self._key_prefix = ''
        self._memory_cache = {}
        self._lock = Lock()

    def init_app(self, app):
        """Initialize cache backend from Flask app config."""
        self._enabled = bool(app.config.get('CACHE_ENABLED', True))
        self._default_timeout = int(app.config.get('CACHE_DEFAULT_TIMEOUT', 120))
        self._key_prefix = app.config.get('CACHE_KEY_PREFIX', '')
        if not self._enabled:
            self._backend = 'memory'
            self._redis_client = None
            self._memory_cache.clear()
            return
        cache_type = app.config.get('CACHE_TYPE', 'RedisCache')
        if cache_type != 'RedisCache':
            self._backend = 'memory'
            return

        try:
            import redis  # pylint: disable=import-outside-toplevel

            redis_url = app.config.get('CACHE_REDIS_URL', 'redis://localhost:6379/0')
            client = redis.Redis.from_url(redis_url)
            client.ping()
            self._redis_client = client
            self._backend = 'redis'
        except Exception:
            self._backend = 'memory'
            self._redis_client = None

    def _prefix(self, key):
        return f'{self._key_prefix}{key}'

    def get(self, key):
        """Get cached value by key, returning None on miss."""
        if not self._enabled:
            return None
        key = self._prefix(key)
        if self._backend == 'redis' and self._redis_client is not None:
            raw = self._redis_client.get(key)
            if raw is None:
                return None
            return json.loads(raw)

        with self._lock:
            item = self._memory_cache.get(key)
            if item is None:
                return None
            expires_at, value = item
            if expires_at is not None and expires_at <= time.time():
                del self._memory_cache[key]
                return None
            return value

    def set(self, key, value, timeout=None):
        """Store cache value with optional timeout in seconds."""
        if not self._enabled:
            return True
        key = self._prefix(key)
        timeout = self._default_timeout if timeout is None else timeout
        if self._backend == 'redis' and self._redis_client is not None:
            payload = json.dumps(value)
            if timeout and timeout > 0:
                self._redis_client.setex(key, timeout, payload)
            else:
                self._redis_client.set(key, payload)
            return True

        with self._lock:
            expires_at = time.time() + timeout if timeout and timeout > 0 else None
            self._memory_cache[key] = (expires_at, value)
        return True

    def delete(self, key):
        """Delete cached value by key."""
        if not self._enabled:
            return True
        key = self._prefix(key)
        if self._backend == 'redis' and self._redis_client is not None:
            self._redis_client.delete(key)
            return True

        with self._lock:
            self._memory_cache.pop(key, None)
        return True

    def clear(self):
        """Clear all cached values."""
        if not self._enabled:
            return True
        if self._backend == 'redis' and self._redis_client is not None:
            self._redis_client.flushdb()
            return True

        with self._lock:
            self._memory_cache.clear()
        return True
