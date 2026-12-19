"""Ex 8 · A Block Kit alert with 2 buttons.   python -m exercises.ex08_block_kit
Build the blocks for this lead, run the validator, then paste the JSON into Slack's Block Kit Builder."""
import json
from slack.validate_blocks import validate

lead = {"name": "Nihal Rahman", "course": "Python Basics", "score": "warm", "language": "ml",
        "phone": "+919000000078", "reason": "Asked if classes are in Malayalam.", "deal_id": "50140"}


def build(lead):
    # TODO: header, a section with 4 fields (course, score, language, phone), a "Why" section,
    #       and an actions block with two buttons: "Call now" (action_id call_now, primary) and
    #       "Mark contacted" (action_id mark_contacted). Both buttons carry the deal id as value.
    return []


if __name__ == "__main__":
    blocks = build(lead)
    print(validate(blocks))
    print(json.dumps({"blocks": blocks}, ensure_ascii=False, indent=1))
