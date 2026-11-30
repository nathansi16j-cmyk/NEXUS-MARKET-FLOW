
import requests
import logging

from nexus.config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID
)

log = logging.getLogger("NEXUS.ALERTS")

def send_alert(signal):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log.warning("Telegram not configured")
        return False

    text = (
        "🔵 NEXUS MARKET FLOW\n\n"
        f"Match ID: {signal['event_id']}\n"
        f"Market: {signal['market']}\n"
        f"Selection: {signal['selection']}\n"
        f"Line: {signal['line']}\n\n"
        f"Stoiximan: {signal['stoiximan_odds']}\n"
        f"Fair odds: {signal['reference_odds']}\n"
        f"Difference: +{signal['difference']}%\n"
        f"Signal: {signal['type']}"
    )

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": text
            },
            timeout=15
        )

        response.raise_for_status()
        return response.json().get("ok", False)

    except requests.RequestException:
        log.exception("Telegram sending failed")
        return False
