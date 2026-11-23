import json
from dataclasses import asdict
from datetime import datetime

from scrapers.ch import scrape_ch_events
from scrapers.sg import scrape_sg_events
from scrapers.x import scrape_x_events
from exporter import export_events
from filters import filter_events

def event_time_handle(obj):

    if isinstance(obj, datetime):
        return obj.isoformat()

    raise TypeError


if __name__ == '__main__':



    events = scrape_sg_events() + scrape_x_events() + scrape_ch_events()
    events.sort(key = lambda x: x.start_time)
    filtered_events = filter_events(events, keyword="Yoga")
    for ev in filtered_events:
        print(ev)

    #export_events(events, "events.ics")








