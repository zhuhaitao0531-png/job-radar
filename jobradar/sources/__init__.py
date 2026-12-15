"""Each source module exposes:

    NAME: str                           # key in config [sources.<NAME>]
    fetch(session, cfg) -> list         # network: returns raw payloads
    parse(payload, cfg) -> list[Lead]   # pure: no network, easy to test
"""

from . import (eleduck, freelancer, github, himalayas, hn_freelance, jobicy, remoteok, remotive, v2ex,
               weworkremotely)

ALL = {m.NAME: m for m in (freelancer, remoteok, remotive, jobicy, himalayas, weworkremotely,
                           hn_freelance, v2ex, eleduck, github)}
