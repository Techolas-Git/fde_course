"""M7.08 · Per-user limits, enforced in OUR code (not left to the model, not left to the job board).

The founder's rule (from the discovery call): at most 3 applications a day per client, although the
course job board itself allows 5. Our limit must be the stricter one.

    limit = DailyLimit(per_day=3)
    limit.allow("R04")   # True, True, True, then False until tomorrow
"""
from datetime import date


class DailyLimit:
    def __init__(self, per_day=3, today=date.today):
        self.per_day, self.today, self.used = per_day, today, {}

    def allow(self, user):
        key = (user, self.today())
        if self.used.get(key, 0) >= self.per_day:
            return False
        self.used[key] = self.used.get(key, 0) + 1
        return True

    def left(self, user):
        return self.per_day - self.used.get((user, self.today()), 0)


if __name__ == "__main__":
    d = {"day": date(2026, 12, 17)}
    lim = DailyLimit(3, today=lambda: d["day"])
    print("R04 on 17 Dec:", [lim.allow("R04") for _ in range(4)], "· R01:", lim.allow("R01"))
    d["day"] = date(2026, 12, 18)
    print("R04 on 18 Dec:", lim.allow("R04"), f"({lim.left('R04')} left)")
