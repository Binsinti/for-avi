import os
import re
import smtplib
import ssl
from email.message import EmailMessage

from flask import Flask, current_app, jsonify, render_template, request

app = Flask(__name__, static_folder="public", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

ANSWER_FIELDS = {
    "love_languages": "What are some of your love languages?",
    "comfort": "Is there anything that would make you uncomfortable that I should know?",
    "together": "What's one thing you want to make sure we do together?",
    "meaning": "What does \"liking each other\" mean to you?",
}
CHOICES = {"yes": "Yes", "maybe": "Maybe", "not_now": "Not now"}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class EmailConfigurationError(Exception):
    pass


def send_response_email(choice, answers):
    config = {
        name: os.environ.get(name, "").strip()
        for name in (
            "SMTP_HOST",
            "SMTP_PORT",
            "SMTP_USERNAME",
            "SMTP_PASSWORD",
            "EMAIL_FROM",
            "EMAIL_TO",
        )
    }
    missing = [name for name, value in config.items() if not value]
    if missing:
        raise EmailConfigurationError("Email settings are incomplete.")

    try:
        port = int(config["SMTP_PORT"])
    except ValueError as error:
        raise EmailConfigurationError("SMTP_PORT must be a number.") from error
    if not 1 <= port <= 65535:
        raise EmailConfigurationError("SMTP_PORT is out of range.")
    if not EMAIL_PATTERN.fullmatch(config["EMAIL_FROM"]) or not EMAIL_PATTERN.fullmatch(config["EMAIL_TO"]):
        raise EmailConfigurationError("Email addresses are invalid.")

    message = EmailMessage()
    message["Subject"] = "New response to the Mockingjay question"
    message["From"] = config["EMAIL_FROM"]
    message["To"] = config["EMAIL_TO"]
    message.set_content(
        "A response was submitted.\n\n"
        f"Will you be my mockingjay?: {choice}\n\n"
        + "\n\n".join(
            f"{label}\n{answers.get(key) or '(No answer provided)'}"
            for key, label in ANSWER_FIELDS.items()
        )
    )

    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(config["SMTP_HOST"], port, timeout=10, context=context) as server:
            server.login(config["SMTP_USERNAME"], config["SMTP_PASSWORD"])
            server.send_message(message)
    else:
        with smtplib.SMTP(config["SMTP_HOST"], port, timeout=10) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(config["SMTP_USERNAME"], config["SMTP_PASSWORD"])
            server.send_message(message)


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/responses")
def submit_response():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or set(payload) - {"choice", "answers"}:
        return jsonify(error="Invalid response."), 400

    choice = payload.get("choice")
    if not isinstance(choice, str) or choice not in CHOICES:
        return jsonify(error="Invalid response."), 400

    raw_answers = payload.get("answers", {})
    if not isinstance(raw_answers, dict) or set(raw_answers) - set(ANSWER_FIELDS):
        return jsonify(error="Invalid response."), 400

    answers = {}
    for key in ANSWER_FIELDS:
        value = raw_answers.get(key, "")
        if not isinstance(value, str) or len(value) > 2000:
            return jsonify(error="Invalid response."), 400
        answers[key] = value.strip()
    if choice != "yes" and any(answers.values()):
        return jsonify(error="Invalid response."), 400

    try:
        send_response_email(CHOICES[choice], answers)
    except EmailConfigurationError:
        current_app.logger.error("Response email is not configured correctly.")
        return jsonify(error="Email delivery is unavailable right now."), 503
    except (smtplib.SMTPException, OSError, ValueError) as error:
        current_app.logger.error("Response email delivery failed (%s).", type(error).__name__)
        return jsonify(error="Email delivery failed. Please try again."), 502

    return jsonify(status="sent"), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
