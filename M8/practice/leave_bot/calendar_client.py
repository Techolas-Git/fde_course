import time

# The company calendar service (a stand-in: the real one is an HTTP API in the head office).
HOLIDAYS = {
    "Kalamassery": [("2026-12-25", "Christmas"), ("2027-01-01", "New Year"), ("2027-01-26", "Republic Day")],
    "Coimbatore": [("2026-12-25", "Christmas"), ("2027-01-14", "Pongal"), ("2027-01-26", "Republic Day")],
}


def upcoming_holidays(location):
    time.sleep(0.35)          # the calendar API takes about 350 ms to answer
    return HOLIDAYS.get(location, [])
