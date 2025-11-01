import os
import smtplib
from typing import Iterable, Tuple, Union
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_mail(recipient: Union[str, Iterable[str]], subject: str, body: str) -> Tuple[bool, str]:
    """Send an email via Gmail SMTP.

    Args:
        recipient: single email string or iterable of email strings.
        subject: email subject.
        body: plain-text body.

    Returns:
        (success: bool, message: str)
    """

    smtp_server = "smtp.gmail.com"
    port = 587

    # Prefer environment variables for credentials; fall back to previous values if present
    sender_email = os.environ.get("SMTP_SENDER_EMAIL", "yashvirbbsc@gmail.com")
    sender_password = os.environ.get("SMTP_SENDER_PASSWORD", "wvcw cvnq zpmb xoqx")

    # Normalize recipients to a list
    if isinstance(recipient, str):
        recipients = [recipient]
    else:
        # allow lists/tuples/other iterables
        recipients = list(recipient)

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = ",".join(recipients)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(smtp_server, port, timeout=30) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipients, msg.as_string())
        return True, "Mail sent"
    except Exception as e:
        return False, str(e)
