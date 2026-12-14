"""Each source module exposes:

    NAME: str                      # key in config [sources.<NAME>]
    fetch(session, cfg) -> list    # network: returns raw JSON payloads
    parse(payload, cfg) -> list[Lead]   # pure: no network, easy to test
"""

from . import eleduck, freelancer, github, remoteok

ALL = {m.NAME: m for m in (freelancer, remoteok, eleduck, github)}
