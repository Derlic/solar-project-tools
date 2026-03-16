from toolbox.core.services.log.base_service import LogServiceInterface
from toolbox.core.services.log.providers.structlog.service import StructLogService
from toolbox.core.services.log.providers.structlog.setup import logger


def get_log_service() -> LogServiceInterface:
    return StructLogService(logger)
