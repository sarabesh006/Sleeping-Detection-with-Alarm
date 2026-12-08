import contextlib
import io
import unittest

from main import TelegramNotifier


class TelegramNotifierTests(unittest.TestCase):
    def test_missing_chat_id_disables_telegram_without_raising(self) -> None:
        error_output = io.StringIO()
        with contextlib.redirect_stderr(error_output):
            notifier = TelegramNotifier("bot-token", None)

        self.assertFalse(notifier.enabled)
        self.assertIn("TELEGRAM_CHAT_ID", error_output.getvalue())

    def test_missing_bot_token_disables_telegram_without_raising(self) -> None:
        error_output = io.StringIO()
        with contextlib.redirect_stderr(error_output):
            notifier = TelegramNotifier(None, "chat-id")

        self.assertFalse(notifier.enabled)
        self.assertIn("TELEGRAM_BOT_TOKEN", error_output.getvalue())

    def test_empty_credentials_leave_telegram_disabled(self) -> None:
        notifier = TelegramNotifier("  ", "")

        self.assertFalse(notifier.enabled)


if __name__ == "__main__":
    unittest.main()
