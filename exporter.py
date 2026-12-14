import hashlib

from icalendar import Calendar
from icalendar import Event as IcsEvent
from datetime import timedelta, timezone, datetime


def export_events(events, file="events.ics"):
    cal = Calendar()
    cal.add("prodid", "-//DelftEventBot//TU Delft Events//EN")
    cal.add("version", "2.0")

    for event in events:
        ics_ev = IcsEvent()
        ics_ev.add("uid",hashlib.md5(f"{event.url}{event.title}"
                                     f"{event.start_time.isoformat()}".encode()).hexdigest() + "@delfteventbot")
        ics_ev.add("dtstamp", datetime.now(timezone.utc))
        ics_ev.add("dtstart", event.start_time)
        if event.endtime is not None:
            ics_ev.add("dtend", event.endtime)
        else:
            ics_ev.add("dtend", event.start_time + timedelta(hours = 1))
        ics_ev.add("summary", f"[{event.source}] {event.title}")
        ics_ev.add("location", event.place)
        ics_ev.add("description", f"{event.type} {event.info}\n\n{event.url}")
        cal.add_component(ics_ev)

    with open(file, "wb") as f:
        f.write(cal.to_ical())