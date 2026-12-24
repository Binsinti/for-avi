import os
import unittest
from unittest.mock import patch

from app import EmailConfigurationError, app, send_response_email


class EmailSubmissionTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_includes_christmas_tab_and_gift_section(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'data-t="xmas"', response.data)
        self.assertIn(b'id="p-xmas"', response.data)

    def test_gift_page_is_served(self):
        response = self.client.get("/gift")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"A little something for you", response.data)
        self.assertIn(b'id="s-flowers"', response.data)

    def test_yes_sends_all_text_answers(self):
        answers = {
            "love_languages": "Words of affirmation",
            "comfort": "Ask before making big plans",
            "together": "Go on a hike",
            "meaning": "Taking time to see where this goes",
        }
        with patch("app.send_response_email") as send_email:
            response = self.client.post(
                "/responses",
                json={"choice": "yes", "answers": answers},
            )

        self.assertEqual(response.status_code, 200)
        send_email.assert_called_once_with("Yes", answers)

    def test_not_now_sends_choice_with_question_answers(self):
        answers = {"meaning": "Taking time to see where this goes"}
        with patch("app.send_response_email") as send_email:
            response = self.client.post(
                "/responses",
                json={"choice": "not_now", "answers": answers},
            )

        self.assertEqual(response.status_code, 200)
        send_email.assert_called_once_with(
            "Not now",
            {
                "love_languages": "",
                "comfort": "",
                "together": "",
                "meaning": "Taking time to see where this goes",
            },
        )

    def test_maybe_sends_question_answers(self):
        answers = {"comfort": "Ask before making big plans"}
        with patch("app.send_response_email") as send_email:
            response = self.client.post(
                "/responses",
                json={"choice": "maybe", "answers": answers},
            )

        self.assertEqual(response.status_code, 200)
        send_email.assert_called_once_with(
            "Maybe",
            {
                "love_languages": "",
                "comfort": "Ask before making big plans",
                "together": "",
                "meaning": "",
            },
        )

    def test_rejects_oversized_answer(self):
        with patch("app.send_response_email") as send_email:
            response = self.client.post(
                "/responses",
                json={"choice": "yes", "answers": {"together": "x" * 2001}},
            )

        self.assertEqual(response.status_code, 400)
        send_email.assert_not_called()

    def test_rejects_non_string_choice(self):
        response = self.client.post(
            "/responses",
            json={"choice": ["yes"], "answers": {}},
        )

        self.assertEqual(response.status_code, 400)

    def test_email_configuration_failure_is_reported(self):
        with patch(
            "app.send_response_email",
            side_effect=EmailConfigurationError("missing settings"),
        ):
            response = self.client.post(
                "/responses",
                json={"choice": "maybe", "answers": {}},
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("unavailable", response.get_json()["error"])

    @patch.dict(
        os.environ,
        {
            "SMTP_HOST": "smtp.example.com",
            "SMTP_PORT": "587",
            "SMTP_USERNAME": "smtp-user",
            "SMTP_PASSWORD": "smtp-password",
            "EMAIL_FROM": "sender@example.com",
            "EMAIL_TO": "recipient@example.com",
        },
    )
    @patch("app.smtplib.SMTP")
    def test_sends_plain_text_email_using_starttls(self, smtp):
        server = smtp.return_value.__enter__.return_value
        answers = {
            "love_languages": "Quality time",
            "comfort": "",
            "together": "A walk",
            "meaning": "Being honest with each other",
        }

        send_response_email("Yes", answers)

        smtp.assert_called_once_with("smtp.example.com", 587, timeout=10)
        server.starttls.assert_called_once()
        message = server.send_message.call_args.args[0]
        body = message.get_content()
        self.assertIn("Will you be my mockingjay?: Yes", body)
        self.assertIn("Quality time", body)
        self.assertIn("(No answer provided)", body)
        self.assertIn("A walk", body)
        self.assertIn("Being honest with each other", body)
        self.assertIn('What does "liking each other" mean to you?', body)


if __name__ == "__main__":
    unittest.main()
