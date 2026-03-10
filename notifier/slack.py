"""Slack notification sender (optional)."""

import logging
import os

import requests

logger = logging.getLogger(__name__)


def send_slack(message: str) -> bool:
    """
    Send a message to a Slack channel via webhook.

    Requires SLACK_WEBHOOK_URL in environment.

    Returns:
        True on success, False on failure.
    """
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")

    if not webhook_url:
        logger.debug("Slack webhook not configured — skipping")
        return False

    try:
        resp = requests.post(webhook_url, json={"text": message}, timeout=10)
        resp.raise_for_status()
        return True
    except Exception as exc:
        logger.error("Slack send failed: %s", exc)
        return False
