"""Tests for the notifier module."""

from unittest.mock import patch, MagicMock

from notifier import format_alert, send_notification
from notifier.telegram import send_telegram
from notifier.slack import send_slack


SAMPLE_STARTUP = {
    "name": "VectorFlow",
    "current_domain": "vectorflow.dev",
    "score": 85,
    "mismatch_level": "HIGH",
    "available_domains": ["vectorflow.com", "vectorflow.ai"],
}


class TestFormatAlert:
    """Tests for message formatting."""

    def test_contains_startup_name(self):
        msg = format_alert(SAMPLE_STARTUP)
        assert "VectorFlow" in msg

    def test_contains_score(self):
        msg = format_alert(SAMPLE_STARTUP)
        assert "85/100" in msg

    def test_contains_domains(self):
        msg = format_alert(SAMPLE_STARTUP)
        assert "vectorflow.com" in msg
        assert "vectorflow.ai" in msg

    def test_contains_hint(self):
        msg = format_alert(SAMPLE_STARTUP)
        assert "Hint" in msg

    def test_no_domains(self):
        startup = {**SAMPLE_STARTUP, "available_domains": []}
        msg = format_alert(startup)
        assert "(none)" in msg


class TestSendTelegram:
    """Tests for Telegram sender."""

    @patch("notifier.telegram.requests.post")
    @patch.dict("os.environ", {
        "TELEGRAM_BOT_TOKEN": "test_token",
        "TELEGRAM_CHAT_ID": "12345",
    })
    def test_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        assert send_telegram("Hello") is True
        mock_post.assert_called_once()

    @patch("notifier.telegram.requests.post")
    @patch.dict("os.environ", {
        "TELEGRAM_BOT_TOKEN": "test_token",
        "TELEGRAM_CHAT_ID": "12345",
    })
    def test_failure(self, mock_post):
        mock_post.side_effect = Exception("Network error")
        assert send_telegram("Hello") is False

    @patch.dict("os.environ", {}, clear=True)
    def test_missing_credentials(self):
        assert send_telegram("Hello") is False


class TestSendSlack:
    """Tests for Slack sender."""

    @patch("notifier.slack.requests.post")
    @patch.dict("os.environ", {"SLACK_WEBHOOK_URL": "https://hooks.slack.com/test"})
    def test_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        assert send_slack("Hello") is True

    @patch.dict("os.environ", {}, clear=True)
    def test_missing_webhook(self):
        assert send_slack("Hello") is False


class TestSendNotification:
    """Tests for the notification dispatcher."""

    @patch("notifier.send_slack", return_value=False)
    @patch("notifier.send_telegram", return_value=True)
    def test_dispatches_to_telegram(self, mock_tg, mock_sl):
        send_notification(SAMPLE_STARTUP)
        mock_tg.assert_called_once()
        # The formatted message should contain the startup name
        call_args = mock_tg.call_args[0][0]
        assert "VectorFlow" in call_args

    @patch("notifier.send_slack", return_value=False)
    @patch("notifier.send_telegram", return_value=False)
    def test_handles_all_channels_failing(self, mock_tg, mock_sl):
        # Should not raise, just log
        send_notification(SAMPLE_STARTUP)
