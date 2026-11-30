
import time
import logging

from nexus.config import SCAN_INTERVAL
from nexus.database import initialize
from nexus.scanner import scan

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

log = logging.getLogger("NEXUS.WORKER")

def main():
    log.info("NEXUS MARKET FLOW 2.0 STARTING")

    initialize()

    while True:
        try:
            scan()
        except Exception:
            log.exception("Scanner error")

        time.sleep(max(15, SCAN_INTERVAL))

if __name__ == "__main__":
    main()
