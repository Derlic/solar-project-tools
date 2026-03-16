from fastapi_events.dispatcher import dispatch

from toolbox.core.services.events.base_event import BaseEvent
from toolbox.core.services.events.base_service import EventsServiceInterface


class FastAPIEventsService(EventsServiceInterface):
    def dispatch(self, event: BaseEvent) -> None:
        dispatch(event)
