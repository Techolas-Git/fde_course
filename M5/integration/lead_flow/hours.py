"""Working hours (a hidden fact from the M5.04 discovery call): counsellors work 9 AM–6 PM, Monday to Saturday.
Alerts outside those hours wait until the next opening (9 AM). Times are India Standard Time (IST)."""
import datetime as dt

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
OPEN, CLOSE = dt.time(9, 0), dt.time(18, 0)
WORKDAYS = {0, 1, 2, 3, 4, 5}  # Mon–Sat. Sunday closed (confirm with the client; holidays not handled yet)


def is_open(now):
    now = now.astimezone(IST)
    return now.weekday() in WORKDAYS and OPEN <= now.time() < CLOSE


def next_open(now):
    """The next moment counsellors are working (now itself if open)."""
    now = now.astimezone(IST)
    if is_open(now):
        return now
    day = now.date() if now.time() < OPEN else now.date() + dt.timedelta(days=1)
    while day.weekday() not in WORKDAYS:
        day += dt.timedelta(days=1)
    return dt.datetime.combine(day, OPEN, tzinfo=IST)


if __name__ == "__main__":
    for s in ["2026-12-08T10:42:00", "2026-12-08T17:59:00", "2026-12-08T18:00:00", "2026-12-08T23:58:00",
              "2026-12-09T08:10:00", "2026-12-12T19:20:00", "2026-12-13T11:00:00"]:
        t = dt.datetime.fromisoformat(s).replace(tzinfo=IST)
        n = next_open(t)
        print(f"{t:%a %d %b %H:%M} -> {'alert now' if n == t else 'queue until ' + n.strftime('%a %d %b %H:%M')}")
