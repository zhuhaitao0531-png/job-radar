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
        self.s.headers["User-Agent"] = "job-radar/0.2 (+https://github.com/zhuhaitao0531-png/job-radar; low-rate public API reader)"
        retry = Retry(total=3, backoff_factor=1.5, status_forcelist=(429, 500, 502, 503, 504))
        self.s.mount("https://", HTTPAdapter(max_retries=retry))

    def get_json(self, url: str, min_interval: float | None = None, headers: dict | None = None, **params):
        return self._get(url, min_interval, headers, params).json()

    def get_text(self, url: str, min_interval: float | None = None, headers: dict | None = None, **params) -> str:
        r = self._get(url, min_interval, headers, params)
        r.encoding = r.encoding or "utf-8"
        return r.text

    def _get(self, url, min_interval, headers, params):
        gap = self.min_interval if min_interval is None else max(min_interval, self.min_interval)
        wait = gap - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        try:
            r = self.s.get(url, params=params or None, headers=headers, timeout=self.timeout)
        finally:
            self._last = time.monotonic()
        r.raise_for_status()
        return r
