import json
from datetime import datetime
from pathlib import Path

from scrapers.ch import scrape_ch_events
from scrapers.sg import scrape_sg_events
from scrapers.x import scrape_x_events
from scrapers.steck import scrape_steck_events

if __name__ == '__main__':
    events = scrape_x_events() + scrape_ch_events() + scrape_sg_events() + scrape_steck_events()
    events.sort(key= lambda x: x.start_time)
    Path("data").mkdir(exist_ok=True)
    payload = {"last_updated": datetime.now().isoformat(),
               "events": [ev.to_dict() for ev in events]}
    with open("data/events.json", "w", encoding="utf-8") as f:
        json.dump(payload, ensure_ascii=False, indent=2, fp = f)
