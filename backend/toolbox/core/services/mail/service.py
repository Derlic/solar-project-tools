from typing import Annotated

from fastapi import Depends

from toolbox.core.services.mail.base_service import MailServiceInterface
from toolbox.core.services.mail.providers.aiosmtplib.service import (
    AioSmtpLibMailService,
)
from toolbox.core.services.queue import QueueServiceInterface, get_queue_service


def get_mail_service(
    queue_service: Annotated[QueueServiceInterface, Depends(get_queue_service)],
) -> MailServiceInterface:
    return AioSmtpLibMailService(queue_service)
