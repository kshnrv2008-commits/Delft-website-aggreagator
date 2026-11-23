import time
import urllib.parse
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from requests import RequestException

from models import Event, TicketOption
from scrapers.x import handle_price

DUTCH_MAPPED_TO_ENGLISH_MONTHS={
    "januari": "January",
    "februari": "February",
    "maart": "March",
    "mei": "May",
    "juni": "June",
    "juli": "July",
    "augustus": "August",
    "oktober": "October"
}

def scrape_sg_events() -> list[Event]:
    url = "https://www.tudelft.nl/sg/events"
    headers = {"User-Agent": "DelftEventBot/1.0 (Student-Project)"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except RequestException as e:
        return []


    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all("div", {"class": "sm-12 md-6 lg-4"})

    events = []

    for card in cards:
        try:
            a_tag = card.find("a", href = True)
            link = urllib.parse.urljoin(url, a_tag["href"])
            kind_tag = card.find("p", class_=lambda x: x and "label-keywords" in x)
            kind = kind_tag.get_text(strip=True) if kind_tag else "Event"
            event = parse_card(link, kind)

            if event and event.start_time > datetime.now():
                events.append(event)
            time.sleep(0.5)
        except Exception as e:
            print(f"Failed to parse card {cards.index(card)}\n{e}")
    return events







def parse_card(link, kind) -> "Event":
    headers = {"User-Agent": "DelftEventBot/1.0 (Student-Project)"}
    response = requests.get(link, headers=headers, timeout=10)

    event = BeautifulSoup(response.text, "html.parser")
    h1 = event.find("h1")
    title = h1.get_text(strip=True) if h1 else ""

    practical_info = []
    for div in event.find_all("div", class_= lambda x: x and "frame-type-header" in x):
        text = div.get_text(strip=True)
        if len(text.split("|"))>3:
            practical_info = [part.strip() for part in text.split("|")]
            date_info_in_dutch = practical_info[0].split(" ")
            date_info_in_dutch[2] = translate_month(date_info_in_dutch[2])
            practical_info[0] = " ".join(date_info_in_dutch[1:])
            break

    date = datetime.strptime(f"{practical_info[0]} {practical_info[1][:5]}", "%d %B %Y %H:%M")
    place = practical_info[2]

    text_div = event.find("div", class_= lambda x: x and "frame-type-text" in x)
    if text_div:
        first_p_tag = text_div.find("p")
        raw_desc = first_p_tag.get_text(strip=True) if first_p_tag else text_div.get_text(strip=True)
    else:
        raw_desc = " "

    if len(raw_desc) > 200:
        raw_desc = raw_desc[:200] + "..."
    info = f"Language: {practical_info[3]} {raw_desc}"


    tickets = []
    for reg_div in event.find_all("div", class_=lambda x: x and "frame-type-sitetud_singlebutton" in x):
        btn = reg_div.find("a")
        if btn:
            text = btn.get_text(strip=True)
            if any(word in text for word in("register", "registration", "aanmelden", "ticket")):
                tickets.append(TicketOption(price=handle_price("unknown"), details=[text]))
                break
    return Event(title, kind, info, place, "Studium Generale", link, date, tickets)

def translate_month(month):
    return DUTCH_MAPPED_TO_ENGLISH_MONTHS.get(month.lower().strip(), month.capitalize())