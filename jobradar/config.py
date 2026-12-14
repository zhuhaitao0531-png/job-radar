from __future__ import annotations

import tomllib
from importlib import resources
from pathlib import Path


def load_config(path: str | Path | None = None) -> dict:
    """Load the bundled defaults, then overlay a user config file if given."""
    cfg = tomllib.loads(resources.files("jobradar").joinpath("default_config.toml").read_text(encoding="utf-8"))
    if path:
        user = tomllib.loads(Path(path).read_text(encoding="utf-8"))
        cfg = _merge(cfg, user)
    return cfg


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v  # lists (e.g. skills) replace rather than append
    return out
