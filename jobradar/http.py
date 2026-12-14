from __future__ import annotations

import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class PoliteSession:
    """requests.Session with retries and a minimum delay between requests.

    job-radar only reads public endpoints. Keep `min_interval` at 1s or more.
    """

    def __init__(self, min_interval: float = 1.2, timeout: float = 30.0):
        self.min_interval = min_interval
        self.timeout = timeout
        self._last = 0.0
        self.s = requests.Session()
        self.s.headers["User-Agent"] = "job-radar/0.1 (+https://github.com; low-rate public API reader)"
        retry = Retry(total=3, backoff_factor=1.5, status_forcelist=(429, 500, 502, 503, 504))
        self.s.mount("https://", HTTPAdapter(max_retries=retry))

    def get_json(self, url: str, min_interval: float | None = None, headers: dict | None = None, **params):
        gap = self.min_interval if min_interval is None else max(min_interval, self.min_interval)
        wait = gap - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        try:
            r = self.s.get(url, params=params or None, headers=headers, timeout=self.timeout)
        finally:
            self._last = time.monotonic()
        r.raise_for_status()
        return r.json()
