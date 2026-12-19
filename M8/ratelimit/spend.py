"""A daily rupee cap per user: rate limits stop floods; this stops one user (or a stolen login) running up the
bill slowly. Checked BEFORE the model call with an estimate, recorded AFTER with the real cost."""
import datetime


class DailySpend:
    def __init__(self, cap_rupees, today=lambda: datetime.date.today().isoformat()):
        self.cap, self.today, self.spent = cap_rupees, today, {}

    def allowed(self, user, estimate):
        return self.spent.get((user, self.today()), 0.0) + estimate <= self.cap

    def record(self, user, rupees):
        k = (user, self.today())
        self.spent[k] = round(self.spent.get(k, 0.0) + rupees, 4)
        return self.spent[k]
