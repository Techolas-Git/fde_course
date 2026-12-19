"""Course-made people, places and dates for the partner cases. Every name is invented; contact details are
codes (C-0001), never real phone numbers or emails."""
import random
from datetime import date, timedelta

FIRST = ("Anil Arjun Asha Bindu Deepa Gopika Hari Jaya Jibin Lekshmi Manu Meera Nikhil Nisha Rahul Reshma Sajan "
         "Sandeep Shilpa Sreeja Sunil Teena Vinod Vishnu Aswathy Fathima Rizwan Shabna Thomas Annie Joseph Mariya "
         "Ajmal Safiya Gokul Keerthana Midhun Neethu Prasad Remya").split()
LAST = ("Nair Menon Pillai Kurian Varghese Joseph Thomas Rahman Haneef Krishnan Panicker Mathew George Babu Das "
        "Kumar Warrier Namboothiri Abraham Chacko").split()


def rng(seed):
    return random.Random(seed)


def person(r):
    return f"{r.choice(FIRST)} {r.choice(LAST)}"


def day(today, back):
    return (date.fromisoformat(today) - timedelta(days=back)).isoformat()


def ahead(today, n):
    return (date.fromisoformat(today) + timedelta(days=n)).isoformat()
