import requests
from bs4 import BeautifulSoup
from datetime import datetime


from models import Event, TicketOption
from scrapers.x import handle_price


def parse_event_card(event) -> "Event":


    event_title = elem.get_text(strip = True) if (elem := event.find("h5", {"class": "col-12 card-title mb-1"})) else "General"
    event_type = elem.get_text(strip = True) if (elem := event.find("div", {"class": "badge badge-secondary text-white"})) else "General"

    time = event.find("i", class_ = lambda c: c and "fa-calendar" in c)
    if time:
        span = time.find_next_sibling("span")
        event_time = span.get_text(strip = True) if span else "NOT LISTED"
    else:
        event_time = "NOT LISTED"

    event_date_time = datetime.strptime(event_time, "%Y-%m-%d @ %H:%M")



    event_info = elem.get_text(strip = True) if (elem := event.find("span", {"data-markdown": "enable"})) else "General"

    icon = event.find("i", class_= lambda c: c and "fa-map-marker" in c)
    if icon:
        span = icon.find_next_sibling("span")
        event_place = span.get_text(strip = True) if span else "Check on the website"
    else:
        event_place = "Check on the website"



    event_sub_info = event.find_all("div", {"class": "card-body bg-transparent text-center my-4"})
    tickets = []
    for info in event_sub_info:
        price = elem.get_text(strip = True) if(elem := info.find("h1")) else "Unknown"
        price = handle_price(price)
        restrictions = info.find_all("small")
        split = [res.get_text().split() for res in restrictions if res.get_text()]
        details = [" ".join(s) for s in split]
        tickets.append(TicketOption(price, details))

    return Event(event_title, event_type, event_info, event_place, "W.I.S.V. 'Christiaan Huygens'", "https://ch.tudelft.nl/events/", event_date_time, tickets)

def scrape_ch_events() -> list[Event]:
    url = "https://ch.tudelft.nl/events/"
    headers = {"User-Agent": "DelftEventBot/1.0 (Student-Project)"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all("div", {"class": "card mb-4"})

    events = []
    for card in cards:
        try:
            event = parse_event_card(card)
            if event.type != "General" and event.title != "General" and event.start_time > datetime.now():
                events.append(event)
        except Exception as e:
            print(f"Skipping malformed card: {e}")

    return events

