from datetime import datetime, timedelta


def filter_events(events, max_price: float | None = None,
                  sources: list[str] | None = None,
                  days_ahead: int | None = None,
                  keyword: str | None = None,
                  include_unknown_prices: bool = True):
    filtered_events = [ev for ev in events]
    if sources is not None:
        sources = [s.lower().strip() for s in sources]

    for event in events:
        if sources is not None and event in filtered_events:
            if event.source.lower() not in sources:
                filtered_events.remove(event)

    for event in events:
        if days_ahead is not None and event in filtered_events:
            if event.start_time > datetime.now() + timedelta(days=days_ahead):
                filtered_events.remove(event)

    for event in events:
        if keyword is not None and event in filtered_events:
            if keyword.lower().strip() not in event.type.lower() and keyword.lower().strip() not in event.info.lower() and keyword.lower().strip() not in event.title.lower() and keyword.lower().strip() not in event.place.lower():
                filtered_events.remove(event)


    for event in events:
        if max_price is not None and event in filtered_events:
            passes_price = (
                not event.tickets
                or (include_unknown_prices and any(t.price is None for t in event.tickets))
                or any(t.price is not None and t.price <= max_price for t in event.tickets)
            )
            if not passes_price:
                filtered_events.remove(event)

    return filtered_events