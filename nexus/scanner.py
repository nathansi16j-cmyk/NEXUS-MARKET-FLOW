
import logging

from nexus.providers import fetch_all
from nexus.engine import compare_odds, classify_signal
from nexus.database import save_odds, save_alert
from nexus.alerts import send_alert

log = logging.getLogger("NEXUS.SCANNER")

def scan():
    rows = fetch_all()

    if not rows:
        log.info("No provider data available")
        return

    save_odds(rows)

    signals = compare_odds(rows)

    for signal in signals:
        signal_type = classify_signal(signal["score"])

        if not signal_type:
            continue

        signal["type"] = signal_type

        if send_alert(signal):
            save_alert(
                signal["event_id"],
                signal_type,
                signal["score"],
                signal
            )
            log.info("Alert sent: %s", signal_type)
