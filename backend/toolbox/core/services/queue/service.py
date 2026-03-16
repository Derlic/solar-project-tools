from typing import Any

from toolbox.core.services.queue.base_service import QueueServiceInterface
from toolbox.core.services.queue.providers.taskiq.decorators import (
    TaskiqQueuedDecorator,
)
from toolbox.core.services.queue.providers.taskiq.service import TaskiqQueueService
from toolbox.core.services.queue.providers.taskiq.setup import broker


def get_queue_service() -> QueueServiceInterface:
    return TaskiqQueueService(broker)


def get_queued_decorator() -> Any:
    return TaskiqQueuedDecorator(broker)
