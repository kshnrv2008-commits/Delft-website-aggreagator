import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timedelta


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
    endtime: datetime | None = None

    def to_dict(self):
        iso_start_time = self.start_time.isoformat()
        iso_end_time = self.endtime.isoformat() if self.endtime is not None else (self.start_time+timedelta(hours=1)).isoformat()
        ticket_dict = [{"price": t.price, "details":t.details} for t in self.tickets]
        hash_id = hashlib.md5(f"{self.source}{self.title}{self.start_time.isoformat()}".encode()).hexdigest()

        return {
            "id": hash_id,
            "title": self.title,
            "type": self.type,
            "info": self.info,
            "place": self.place,
            "source": self.source,
            "url": self.url,
            "start_time": iso_start_time,
            "end_time": iso_end_time,
            "tickets": ticket_dict
        }


