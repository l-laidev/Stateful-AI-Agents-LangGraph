import random
import time
from pydantic import EmailStr
from chains.notice_extraction import NoticeEmailExtract
from utils.logging_config import LOGGER


def send_escalation_email(
    notice_email_extract: NoticeEmailExtract,
    escalation_emails: list[EmailStr],
) -> None:
    """Simulate sending emails"""
    LOGGER.info("Sending escalation emails...")
    for email in escalation_emails:
        time.sleep(1)
        LOGGER.info(f"Escalation email send to {email}")

