"""Exercise 6 (error handling): 50 failures from one outage -> ONE alert (+ one "recovered").

TODO: finish GroupingAlerter.failure() and .resolve() so this script prints exactly 3 messages:
  1. ALERT for the CRM outage (first failure)
  2. ALERT for the LLM timeout (a different incident)
  3. RECOVERED for the CRM outage, saying 50 failures were grouped
"""


class GroupingAlerter:
    def __init__(self, post):
        self.post = post
        self.open = {}

    def failure(self, workflow, kind, detail):
        raise NotImplementedError  # TODO: first failure of (workflow, kind) posts; repeats only count

    def resolve(self, workflow, kind):
        raise NotImplementedError  # TODO: post one RECOVERED line with the count, then forget the incident


if __name__ == "__main__":
    sent = []
    a = GroupingAlerter(sent.append)
    for i in range(50):
        a.failure("Lead intake", "CRM 503", f"lead {i} could not be saved")
    a.failure("Lead intake", "LLM timeout", "qualification timed out")
    a.resolve("Lead intake", "CRM 503")
    print(f"{len(sent)} messages:")
    for m in sent:
        print(" ", m)
