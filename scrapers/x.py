import re
import time
import traceback
import urllib.parse

from datetime import datetime

import requests
from bs4 import BeautifulSoup

from models import TicketOption, Event


def scrape_x_events():
    url = "https://www.x.tudelft.nl/en/overview-a-z?activityLabel=00000006"
    headers = {"User-Agent": "DelftEventBot/1.0 (Student-Project)"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all(name = "article" , attrs={"class":"col-12 col-md-4 mb-4 card--item card--agenda"})

    events = []
    for card in cards:
        try:
            kind = card.find("span", {"class": "badge badge-dark mr-2"}).get_text(strip=True)
            title = card.find("h5", {"class": "card-title"}).get_text(strip=True)
            a_tag = card.find("a", href = True)
            link = urllib.parse.urljoin(url, a_tag["href"])
            event = parse_x_detail_page(link, title, kind)
            if event and event.start_time > datetime.now():
                events.append(event)
            time.sleep(0.5)
        except Exception as e:
            print(f"Failed to parse card {cards.index(card)}\n{e}")

    return events

def parse_x_detail_page(url, title, kind):

    headers = {"User-Agent": "DelftEventBot/1.0 (Student-Project)"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    lead_p = soup.find("p", class_="lead")
    if lead_p:
        full_lead = " ".join(lead_p.get_text().split())
        description = full_lead.split("|")[-1].strip()
    else:
        description = ""

    h2 = soup.find("h2", string= lambda x: x and "Practical information" in x)
    p_tag = h2.find_next_sibling("p") if h2 else None
    if not p_tag:
        content = soup.find("div", class_ = "has-user-content")
        if content:
            p_tag = content.find(
                "p",
                string=re.compile(r"\|.*\b\d{1,2}[:.]\d{2}\b")
            )
    if not p_tag:
        return None
    for br in p_tag.find_all("br"):
        br.replace_with("\n")
    raw_text = p_tag.get_text().splitlines()[0]

    practical_info = [part.strip() for part in raw_text.split("|")]

    first_token = practical_info[0].split(" ", 1)[0]
    if first_token.isdigit():
        date_no_weekday = practical_info[0]
    else:
        date_no_weekday = practical_info[0].split(" ", 1)[1]
    time_str = f"{practical_info[1][:2]}:{practical_info[1][3:5]}"
    raw_date = f"{date_no_weekday} {time_str}"
    try:
        event_date_time = datetime.strptime(raw_date, "%d %B %Y %H:%M")
    except ValueError as v :
        event_date_time = datetime.strptime(f"{date_no_weekday} {datetime.now().year} {time_str}", f"%d %B %Y %H:%M")
        if event_date_time < datetime.now():
            event_date_time = event_date_time.replace(year=event_date_time.year + 1)

    place = practical_info[2]

    options = []
    if( len(practical_info) >3 and "€" in practical_info[3]):
        clean_info = practical_info[3].replace("\xa0", " ")
        tickets = clean_info.split(", ")
        for ticket in tickets:
            parts = ticket.strip().rsplit(" ", 1)
            if len(parts) == 2:
                parts[1] = handle_price(parts[1].strip())
                options.append(TicketOption(parts[1], [parts[0]]))


    return Event(title, kind, description, place, "X TU Delft", url, event_date_time, options)


def handle_price(price):
    if price.lower() == "unknown":
        return None
    if price.lower() == "free":
        return 0
    price = price.replace("-", "")
    price = price.replace(",", ".")
    price = price.replace("€", "")

    return float(price)