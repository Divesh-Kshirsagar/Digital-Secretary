import logging
import aiosmtplib
from email.message import EmailMessage
from core.config import settings

logger = logging.getLogger(__name__)


async def _send_email(to_email: str, subject: str, html_content: str) -> None:
    if not settings.SMTP_HOST:
        logger.warning("SMTP_HOST not set. Email not sent.")
        return

    message = EmailMessage()
    message["From"] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>"
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content("Please enable HTML to view this email.")
    message.add_alternative(html_content, subtype="html")

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USERNAME or None,
            password=settings.SMTP_PASSWORD or None,
            use_tls=settings.SMTP_USE_TLS,
        )
        logger.info(f"Email sent successfully to {to_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")


async def send_verification_email(email: str, token: str) -> None:
    subject = "Verify your email - Digital Secretary"
    link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    html_content = f"""
    <html>
        <body>
            <h2>Welcome to Digital Secretary!</h2>
            <p>Please verify your email address by clicking the link below:</p>
            <p><a href="{link}">{link}</a></p>
            <p>If you didn't create an account, you can safely ignore this email.</p>
        </body>
    </html>
    """
    await _send_email(email, subject, html_content)


async def send_password_reset_email(email: str, token: str) -> None:
    subject = "Reset your password - Digital Secretary"
    link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    html_content = f"""
    <html>
        <body>
            <h2>Password Reset Request</h2>
            <p>We received a request to reset your password. Click the link below to set a new one:</p>
            <p><a href="{link}">{link}</a></p>
            <p>If you didn't request this, you can safely ignore this email.</p>
            <p>This link will expire in 2 hours.</p>
        </body>
    </html>
    """
    await _send_email(email, subject, html_content)


async def send_welcome_email(email: str, name: str) -> None:
    subject = f"Welcome to Digital Secretary, {name}!"
    html_content = f"""
    <html>
        <body>
            <h2>Hi {name}!</h2>
            <p>We're excited to have you on board Digital Secretary.</p>
            <p>Let's get started on managing your projects!</p>
        </body>
    </html>
    """
    await _send_email(email, subject, html_content)
