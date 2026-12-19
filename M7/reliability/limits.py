"""M7.11 · Budgets: steps, tokens and rupees per RUN, and rupees per USER per DAY. Stop cleanly, never mid-action.

    python3 reliability/limits.py

A budget is checked BEFORE each model call or tool call (will this step fit?) and after (record what it cost).
When it runs out the agent stops with an honest message and keeps what it has; it never guesses to finish.
"""
from collections import defaultdict
from dataclasses import dataclass, field


class BudgetExceeded(Exception):
    pass


@dataclass
class RunBudget:
    max_steps: int = 8
    max_tokens: int = 20_000
    max_rs: float = 0.05
    steps: int = 0
    tokens: int = 0
    rs: float = 0.0

    def check(self, next_rs=0.0, next_tokens=0):
        if self.steps + 1 > self.max_steps:
            raise BudgetExceeded(f"step limit {self.max_steps} reached")
        if self.tokens + next_tokens > self.max_tokens:
            raise BudgetExceeded(f"token budget {self.max_tokens:,} would be passed")
        if self.rs + next_rs > self.max_rs:
            raise BudgetExceeded(f"Rs {self.max_rs:.2f} budget for this run would be passed")

    def record(self, rs=0.0, tokens=0):
        self.steps += 1
        self.tokens += tokens
        self.rs += rs

    def line(self):
        return f"{self.steps}/{self.max_steps} steps · {self.tokens:,} tokens · Rs {self.rs:.4f} of Rs {self.max_rs:.2f}"


@dataclass
class DailyLedger:
    """Rupees per user per day, and for the whole app per day (the key's spending cap is the last line of defence)."""
    per_user_rs: float = 2.0
    app_rs: float = 500.0
    spent: dict = field(default_factory=lambda: defaultdict(float))

    def allow(self, user, day, rs):
        if self.spent[(user, day)] + rs > self.per_user_rs:
            raise BudgetExceeded(f"{user} has reached the daily limit of Rs {self.per_user_rs:.2f}")
        if sum(v for (u, d), v in self.spent.items() if d == day) + rs > self.app_rs:
            raise BudgetExceeded(f"the app's daily Rs {self.app_rs:.0f} is used up; alert sent to the team")
        self.spent[(user, day)] += rs


if __name__ == "__main__":
    b = RunBudget(max_steps=20, max_rs=0.01)
    try:
        while True:
            b.check(next_rs=0.0012, next_tokens=900)
            b.record(rs=0.0012, tokens=900)
    except BudgetExceeded as e:
        print(f"run stopped cleanly: {e} ({b.line()})")
    led = DailyLedger(per_user_rs=0.05)
    for i in range(6):
        try:
            led.allow("R04", "day 1", 0.012)
            print(f"request {i + 1}: ok (Rs {led.spent[('R04', 'day 1')]:.3f} of the daily Rs {led.per_user_rs:.2f} used)")
        except BudgetExceeded as e:
            print(f"request {i + 1}: refused - {e}")
