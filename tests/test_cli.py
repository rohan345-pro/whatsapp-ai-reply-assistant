import io
import unittest
from unittest.mock import patch

from whatsapp_ai_reply_assistant.api import APIError
from whatsapp_ai_reply_assistant.cli import main


class CLITests(unittest.TestCase):
    @patch("whatsapp_ai_reply_assistant.cli.draft_reply", return_value="Hello! How can I help?")
    def test_draft_prints_reply_without_sending(self, mock_draft):
        stdout = io.StringIO()

        with patch("sys.stdout", stdout):
            exit_code = main(["draft", "Hello"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip(), "Hello! How can I help?")
        mock_draft.assert_called_once_with("Hello", model=None)

    @patch("whatsapp_ai_reply_assistant.cli.send_whatsapp_message")
    def test_send_refuses_to_send_without_confirm(self, mock_send):
        stderr = io.StringIO()

        with patch("sys.stderr", stderr):
            exit_code = main(["send", "--to", "15551234567", "--message", "Hello"])

        self.assertEqual(exit_code, 2)
        self.assertIn("Refusing to send without --confirm", stderr.getvalue())
        mock_send.assert_not_called()

    @patch("whatsapp_ai_reply_assistant.cli.send_whatsapp_message", return_value="wamid.test")
    def test_send_with_confirm_sends_exact_message(self, mock_send):
        stdout = io.StringIO()

        with patch("sys.stdout", stdout):
            exit_code = main(
                [
                    "send",
                    "--to",
                    "15551234567",
                    "--message",
                    "Thanks for contacting us.",
                    "--confirm",
                ]
            )

        self.assertEqual(exit_code, 0)
        self.assertIn("Sent WhatsApp message wamid.test", stdout.getvalue())
        mock_send.assert_called_once_with("15551234567", "Thanks for contacting us.")

    @patch("whatsapp_ai_reply_assistant.cli.draft_reply", side_effect=APIError("API failed"))
    def test_reports_api_errors(self, mock_draft):
        stderr = io.StringIO()

        with patch("sys.stderr", stderr):
            exit_code = main(["draft", "Hello"])

        self.assertEqual(exit_code, 1)
        self.assertIn("Error: API failed", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
