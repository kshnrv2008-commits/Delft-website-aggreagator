from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class TicketOption:
    price: str
    details: list[str]


@dataclass
class Event:
    title: str
    type: str
    info: str
    place: str
    source: str
    url: str
    start_time: datetime
    tickets: list = field(default_factory=list)




