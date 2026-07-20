import logging

logger = logging.getLogger(__name__)

async def send_verification_email(email: str, token: str) -> None:
    # TODO: Implement actual SMTP sending using aiosmtplib and templates
    logger.info(f"Sending verification email to {email} with token: {token}")

async def send_password_reset_email(email: str, token: str) -> None:
    logger.info(f"Sending password reset email to {email} with token: {token}")

async def send_welcome_email(email: str, name: str) -> None:
    logger.info(f"Sending welcome email to {email}")
