
import logging
import requests

from nexus.config import (
    ZYLA_API_KEY,
    BETWATCH_API_KEY
)

log = logging.getLogger("NEXUS.PROVIDERS")

def fetch_zyla():
    if not ZYLA_API_KEY:
        log.warning("ZYLA_API_KEY not configured")
        return []

    # Connect after confirming the exact Zyla endpoint,
    # headers and response format.
    log.info("Zyla credentials loaded; provider adapter pending.")
    return []

def fetch_betwatch():
    if not BETWATCH_API_KEY:
        log.warning("BETWATCH_API_KEY not configured")
        return []

    # Connect after confirming the current API endpoint
    # and account permissions.
    log.info("Betwatch credentials loaded; provider adapter pending.")
    return []

def fetch_all():
    return fetch_zyla() + fetch_betwatch()
