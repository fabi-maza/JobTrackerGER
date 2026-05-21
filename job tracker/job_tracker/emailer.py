# =============================================================================
# emailer.py — Sends the job results CSV as an email after each run
# Uses Gmail SMTP. Requires EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENT in .env
# =============================================================================

import smtplib
import logging
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import date
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

SENDER   = os.environ.get("EMAIL_SENDER")
PASSWORD = os.environ.get("EMAIL_PASSWORD")
RECIPIENT = os.environ.get("EMAIL_RECIPIENT")
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def send_jobs_email(csv_path: str, job_count: int):
    # Sends the CSV as an email attachment.
    # Skips silently if email credentials are not configured in .env
    if not all([SENDER, PASSWORD, RECIPIENT]):
        logger.warning("Email credentials not set — skipping. Add EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENT to .env")
        return

    try:
        # Build the email
        msg = MIMEMultipart()
        msg["From"] = SENDER
        msg["To"] = RECIPIENT
        msg["Subject"] = f"Job Tracker Results — {date.today()} ({job_count} new jobs)"

        # Email body
        body = f"""Hi Fabian,

Your daily job tracker ran successfully.

{job_count} new jobs were found today.
See the attached CSV for the full list, sorted by fit score.

Best,
Job Tracker Bot
        """
        msg.attach(MIMEText(body, "plain"))

        # Attach the CSV
        with open(csv_path, "rb") as f:
            attachment = MIMEBase("application", "octet-stream")
            attachment.set_payload(f.read())
            encoders.encode_base64(attachment)
            attachment.add_header(
                "Content-Disposition",
                f"attachment; filename=jobs_{date.today()}.csv"
            )
            msg.attach(attachment)

        # Send it
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()  # encrypts the connection
            server.login(SENDER, PASSWORD)
            server.sendmail(SENDER, RECIPIENT, msg.as_string())

        logger.info(f"Email sent to {RECIPIENT} with {job_count} jobs")

    except Exception as e:
        logger.error(f"Failed to send email: {e}")