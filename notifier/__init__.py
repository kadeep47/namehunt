"""Notifier package — formats alerts and dispatches via Telegram / Slack."""

import logging

from notifier.telegram import send_telegram
from notifier.slack import send_slack

logger = logging.getLogger(__name__)


def format_alert(startup: dict) -> str:
    """
    Format a startup opportunity into a human-readable alert message.

    Args:
        startup: Dict with name, current_domain, score, mismatch_level,
                 available_domains (list).
    """
    name = startup.get("name", "Unknown")
    current = startup.get("current_domain", "N/A") or "N/A"
    score = startup.get("score", 0)
    mismatch = startup.get("mismatch_level", "N/A")
    domains = startup.get("available_domains", [])

    domain_lines = "\n".join(f"  • {d} ✅" for d in domains) if domains else "  (none)"

    # Generate a hint based on mismatch level
    hints = {
        "HIGH": "Exact .com available — strong acquisition target.",
        "MEDIUM": "Better TLD available — worth considering.",
        "LOW": "Startup already has a decent domain.",
    }
    hint = hints.get(mismatch, "Review manually.")

    return (
        f"🔥 *NameHunt Alert*\n\n"
        f"*Startup:*   {name}\n"
        f"*Current:*   {current}\n"
        f"*Score:*     {score}/100\n"
        f"*Mismatch:*  {mismatch}\n\n"
        f"*Available Domains:*\n{domain_lines}\n\n"
        f"💡 *Hint:* {hint}"
    )


def send_notification(startup: dict) -> None:
    """
    Format and send an alert for a high-scoring startup.

    Dispatches to Telegram (primary) and Slack (optional).
    """
    message = format_alert(startup)
    tg_ok = send_telegram(message)
    sl_ok = send_slack(message)

    if tg_ok:
        logger.info("Telegram alert sent for %s", startup.get("name"))
    if sl_ok:
        logger.info("Slack alert sent for %s", startup.get("name"))
    if not tg_ok and not sl_ok:
        logger.warning("No notification channel delivered for %s", startup.get("name"))
