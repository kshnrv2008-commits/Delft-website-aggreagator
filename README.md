# Delft Events

A minimalist event aggregator and calendar exporter for student and city events in Delft. Collects upcoming events across four local sources into a unified, filterable interface with `.ics` export support.

## Sources
- **W.I.S.V. 'Christiaan Huygens'** (TU Delft CS & Applied Math study association)
- **X TU Delft** (Sports, culture, and workshops)
- **Studium Generale TU Delft** (Lectures, debates, and science events)
- **Steck** (Club)

## Project Structure
```text
├── data/
│   └── events.json        # Normalized event store served by the API
├── scrapers/
│   ├── ch.py              # W.I.S.V. 'Christiaan Huygens' scraper
│   ├── sg.py              # Studium Generale TU Delft scraper
│   ├── steck.py           # Steck scraper
│   └── x.py               # X TU Delft scraper
├── static/
│   ├── index.html         # Single-page UI (Tailwind CSS)
│   └── app.js             # Client-side filtering, selection state, and .ics export
├── exporter.py            # Calendar (.ics) generation logic
├── filters.py             # Event filtering helpers
├── main.py                # CLI entry point
├── models.py              # Event and TicketOption data models
├── scrape.py              # Orchestrates all scrapers and writes data/events.json
├── server.py              # FastAPI backend serving static files, /api/events, and /api/export.ics
└── requirements.txt       # Python dependencies