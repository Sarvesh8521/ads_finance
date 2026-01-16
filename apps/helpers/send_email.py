import smtplib
from email.mime.text import MIMEText
from threading import Thread
from server.config import SMTP_USER, SMTP_PASS, SMTP_HOST, SMTP_PORT 


def send_email(to_email: str, subject: str, body: str):
    try:
        print(f"[DEBUG] Using SMTP_USER={SMTP_USER}")
        print(f"[DEBUG] Preparing email to {to_email} with subject '{subject}'")
        print(f"[DEBUG] Connecting to SMTP: {SMTP_HOST}:{SMTP_PORT}")

        msg = MIMEText(body, "html")
        msg["Subject"] = subject
        msg["From"] = SMTP_USER
        msg["To"] = to_email

        if SMTP_PORT == 587:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASS)
                server.sendmail(SMTP_USER, to_email, msg.as_string())
        else:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
                server.login(SMTP_USER, SMTP_PASS)
                server.sendmail(SMTP_USER, to_email, msg.as_string())

        print(f"[DEBUG] Reset email sent to {to_email}")

    except smtplib.SMTPAuthenticationError as e:
        print(f"[ERROR] SMTP authentication failed: {e}")
    except smtplib.SMTPConnectError as e:
        print(f"[ERROR] SMTP connection error: {e}")
    except smtplib.SMTPRecipientsRefused as e:
        print(f"[ERROR] Recipient refused: {e}")
    except smtplib.SMTPException as e:
        print(f"[ERROR] General SMTP error: {e}")
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")


def send_email_async(to_email: str, subject: str, body: str):
    print(f"[DEBUG] send_email_async() triggered for {to_email}")
    Thread(target=send_email, args=(to_email, subject, body)).start()
