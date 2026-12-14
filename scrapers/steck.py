import urllib.parse

import requests
from bs4 import BeautifulSoup
from scrapers.sg import translate_month
from datetime import datetime, timedelta

from models import Event, TicketOption


def scrape_steck_events() -> list[Event]:
    url = "https://shop.steck.nl"
    headers = {"User-Agent": "DelftEventBot/1.0 (Student-Project)"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all("div", {"class": "event-summary"})

    events = []

    for card in cards:
        date_info = card.find("h6", class_="event-summary__date").get_text(strip=True).split(", ")
        time_info =[t.strip() for t in date_info[1].split("–")]  # HH:MM - HH:MM  (start - finish)
        day_info = date_info[0].split(" ") # day_of_week, day_of_month, month_name
        day_info[2] = translate_month(day_info[2])
        start_time = datetime.strptime(f"{day_info[1]} {day_info[2]} {datetime.now().year} {time_info[0][:2]}:{time_info[0][3:5]}", "%d %B %Y %H:%M")
        end_time = datetime.strptime(f"{day_info[1]} {day_info[2]} {datetime.now().year} {time_info[1][:2]}:{time_info[1][3:5]}", "%d %B %Y %H:%M")
        if end_time<start_time:
            end_time += timedelta(days =1)
        title = card.find("h3", class_ = "event-summary__title").get_text(strip=True)
        info_tag = card.find("p", class_ = "event-summary__tagline")
        info = info_tag.get_text(strip = True) if info_tag else ""
        type = "Club party"
        place = "Steck, Delft"
        source = "Steck"
        ticket_div = card.find("div", class_= "event-summary__action")
        a_tag = ticket_div.find("a", href = True)
        link = urllib.parse.urljoin(url, a_tag.get("href"))
        tickets = [TicketOption(None, ["Check website"])]
        events.append(Event(title, type, info, place, source, link, start_time, tickets, end_time))
    return events