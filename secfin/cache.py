"""
Simple disk-based caching for SEC API responses.
"""

import json
import hashlib
import time
from pathlib import Path
from typing import Optional, Any


class DiskCache:
    """
    Simple JSON file-based cache with TTL support.

    Parameters
    ----------
    cache_dir : str or Path, optional
        Directory to store cache files. Defaults to ~/.secfin/cache
    ttl : int, default=86400
        Time-to-live in seconds (default: 24 hours)
    enabled : bool, default=True
        Whether caching is enabled
    """

    def __init__(
        self,
        cache_dir: Optional[str] = None,
        ttl: int = 86400,
        enabled: bool = True
    ):
        self.ttl = ttl
        self.enabled = enabled

        if cache_dir:
            self.cache_dir = Path(cache_dir)
        else:
            self.cache_dir = Path.home() / ".secfin" / "cache"

        if self.enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_key(self, url: str) -> str:
        """Generate a cache key from URL."""
        return hashlib.md5(url.encode()).hexdigest()

    def _get_cache_path(self, key: str) -> Path:
        """Get the file path for a cache key."""
        return self.cache_dir / f"{key}.json"

    def get(self, url: str) -> Optional[Any]:
        """
        Get cached data for a URL.

        Parameters
        ----------
        url : str
            The URL to look up

        Returns
        -------
        Any or None
            Cached data if valid, None if not found or expired
        """
        if not self.enabled:
            return None

        key = self._get_cache_key(url)
        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, 'r') as f:
                cached = json.load(f)

            # Check TTL
            if time.time() - cached.get("timestamp", 0) > self.ttl:
                cache_path.unlink()  # Delete expired cache
                return None

            return cached.get("data")
        except (json.JSONDecodeError, IOError):
            return None

    def set(self, url: str, data: Any) -> None:
        """
        Cache data for a URL.

        Parameters
        ----------
        url : str
            The URL to cache
        data : Any
            The data to cache (must be JSON serializable)
        """
        if not self.enabled:
            return

        key = self._get_cache_key(url)
        cache_path = self._get_cache_path(key)

        try:
            with open(cache_path, 'w') as f:
                json.dump({
                    "timestamp": time.time(),
                    "url": url,
                    "data": data
                }, f)
        except IOError:
            pass  # Silently fail if we can't write cache

    def clear(self) -> int:
        """
        Clear all cached data.

        Returns
        -------
        int
            Number of cache files deleted
        """
        if not self.cache_dir.exists():
            return 0

        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                cache_file.unlink()
                count += 1
            except IOError:
                pass
        return count

    def clear_expired(self) -> int:
        """
        Clear only expired cache entries.

        Returns
        -------
        int
            Number of expired cache files deleted
        """
        if not self.cache_dir.exists():
            return 0

        count = 0
        current_time = time.time()

        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, 'r') as f:
                    cached = json.load(f)

                if current_time - cached.get("timestamp", 0) > self.ttl:
                    cache_file.unlink()
                    count += 1
            except (json.JSONDecodeError, IOError):
                # Delete corrupted cache files
                try:
                    cache_file.unlink()
                    count += 1
                except IOError:
                    pass

        return count

    def stats(self) -> dict:
        """
        Get cache statistics.

        Returns
        -------
        dict
            Cache statistics including size and file count
        """
        if not self.cache_dir.exists():
            return {"files": 0, "size_bytes": 0, "size_mb": 0.0}

        files = list(self.cache_dir.glob("*.json"))
        total_size = sum(f.stat().st_size for f in files)

        return {
            "files": len(files),
            "size_bytes": total_size,
            "size_mb": round(total_size / (1024 * 1024), 2)
        }
