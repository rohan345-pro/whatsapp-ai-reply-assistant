import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from whatsapp_ai_reply_assistant.api import (
    APIError,
    ConfigError,
    MISTRAL_CHAT_COMPLETIONS_URL,
    SYSTEM_PROMPT,
    draft_reply,
    post_json,
    send_whatsapp_message,
)


class DraftReplyTests(unittest.TestCase):
    @patch("whatsapp_ai_reply_assistant.api.post_json")
    def test_builds_guarded_mistral_request(self, mock_post):
        mock_post.return_value = {"choices": [{"message": {"content": "  Hello! How can I help?  "}}]}

        result = draft_reply("Hello", api_key="test-key", model="test-model")

        self.assertEqual(result, "Hello! How can I help?")
        mock_post.assert_called_once()
        url, payload, token = mock_post.call_args.args
        self.assertEqual(url, MISTRAL_CHAT_COMPLETIONS_URL)
        self.assertEqual(token, "test-key")
        self.assertEqual(payload["model"], "test-model")
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertEqual(payload["messages"][0]["content"], SYSTEM_PROMPT)
        self.assertEqual(payload["messages"][1], {"role": "user", "content": "Hello"})
        self.assertIn("do not invent", SYSTEM_PROMPT)
        self.assertIn("human support agent", SYSTEM_PROMPT)

    def test_requires_mistral_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError):
                draft_reply("Hello")

    @patch("whatsapp_ai_reply_assistant.api.post_json")
    def test_rejects_empty_mistral_content(self, mock_post):
        mock_post.return_value = {"choices": [{"message": {"content": "  "}}]}

        with self.assertRaises(APIError):
            draft_reply("Hello", api_key="test-key")

    def test_rejects_empty_message(self):
        with self.assertRaises(ValueError):
            draft_reply("  ", api_key="test-key")


class SendWhatsAppMessageTests(unittest.TestCase):
    @patch("whatsapp_ai_reply_assistant.api.post_json")
    def test_builds_meta_cloud_api_request(self, mock_post):
        mock_post.return_value = {"messages": [{"id": "wamid.test"}]}

        result = send_whatsapp_message(
            "15551234567",
            "  Thanks for contacting us.  ",
            access_token="test-token",
            phone_number_id="12345",
            base_url="https://graph.facebook.com/v20.0/",
        )

        self.assertEqual(result, "wamid.test")
        mock_post.assert_called_once()
        url, payload, token = mock_post.call_args.args
        self.assertEqual(url, "https://graph.facebook.com/v20.0/12345/messages")
        self.assertEqual(token, "test-token")
        self.assertEqual(payload["messaging_product"], "whatsapp")
        self.assertEqual(payload["recipient_type"], "individual")
        self.assertEqual(payload["to"], "15551234567")
        self.assertEqual(payload["type"], "text")
        self.assertEqual(payload["text"], {"preview_url": False, "body": "Thanks for contacting us."})

    @patch("whatsapp_ai_reply_assistant.api.post_json")
    def test_rejects_recipient_with_plus_prefix(self, mock_post):
        with self.assertRaises(ValueError):
            send_whatsapp_message(
                "+15551234567",
                "Hello",
                access_token="test-token",
                phone_number_id="12345",
            )
        mock_post.assert_not_called()

    def test_requires_meta_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError):
                send_whatsapp_message("15551234567", "Hello")

    @patch("whatsapp_ai_reply_assistant.api.post_json")
    def test_rejects_missing_meta_message_id(self, mock_post):
        mock_post.return_value = {"messages": []}

        with self.assertRaises(APIError):
            send_whatsapp_message(
                "15551234567",
                "Hello",
                access_token="test-token",
                phone_number_id="12345",
            )


class PostJsonTests(unittest.TestCase):
    @patch("whatsapp_ai_reply_assistant.api.urlopen")
    def test_converts_http_errors_to_api_error(self, mock_urlopen):
        mock_urlopen.side_effect = HTTPError("https://example.com", 500, "Server Error", {}, None)

        with self.assertRaisesRegex(APIError, "HTTP 500"):
            post_json("https://example.com", {}, "test-token")


if __name__ == "__main__":
    unittest.main()
