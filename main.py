import requests
from bs4 import BeautifulSoup
from icalendar import Calendar
from datetime import datetime, timezone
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
    start_time: datetime
    tickets: list = field(default_factory=list)

    @classmethod
    def parse_event_card(cls, event) -> "Event":


        event_title = elem.get_text(strip = True) if (elem := event.find("h5", {"class": "col-12 card-title mb-1"})) else "General"
        event_type = elem.get_text(strip = True) if (elem := event.find("div", {"class": "badge badge-secondary text-white"})) else "General"
        event_time = elem.get_text(strip = True) if (elem := event.find("span")) else ""

        try:
            event_date_time = datetime.strptime(event_time, "%Y-%m-%d @ %H:%M")
        except ValueError as e:
            event_date_time = datetime(2011, 10, 11, 11, 11)

        event_info = elem.get_text(strip = True) if (elem := event.find("span", {"data-markdown": "enable"})) else "General"

        icon = event.find("i", class_= lambda c: c and "fa-map-marker" in c)
        if icon:
            span = icon.find_next_sibling("span")
            event_place = span.get_text(strip = True) if span else "Check on the website"
        else:
            event_place = "Check on the website"

        event_sub_types = event.find_all("h5", {"class": "card-title my-0"})
        sub_types = [sub.text.strip() for sub in event_sub_types]


        event_sub_info = event.find_all("div", {"class": "card-body bg-transparent text-center my-4"})
        tickets = []
        for info in event_sub_info:
            price = elem.get_text(strip = True) if(elem := info.find("h1")) else "Unknown"
            restrictions = info.find_all("small")
            split = [res.get_text().split() for res in restrictions if res.get_text()]
            details = [" ".join(s) for s in split]
            tickets.append(TicketOption(price, details))

        return cls(event_title, event_type, event_info, event_place, event_date_time, tickets)









if __name__ == '__main__':
    data = requests.get("https://ch.tudelft.nl/events/feed/?ical=1")
    soup = BeautifulSoup(data.text, "html.parser")
    events = soup.find_all("div", {"class": "card mb-4"})
    parsed_events = []
    for e in events:
        try:
            parsed_events.append(Event.parse_event_card(e))

        except Exception as err:
            print(f"Skipping malformed card: {err}")


    filtered_events = [
        e for e in parsed_events
        if e.type != "General" and e.title != "General" and e.start_time > datetime.now()
    ]

    filtered_events.sort(key=lambda e: e.start_time)

    print(f"Total valid upcoming events found: {len(filtered_events)}\n")

    for event in filtered_events:
        print(f"[{event.start_time.strftime('%a, %d %b %H:%M')}] {event.title} ({event.type}) @ {event.place}")



