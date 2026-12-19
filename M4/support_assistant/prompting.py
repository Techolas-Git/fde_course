"""The support assistant's system prompt now comes from a versioned TEMPLATE (M4.06)."""
from prompts.loader import load_prompt
from .policy import FACTS, STORE_NAME


def system_prompt(version="latest", name="support_system"):
    """Render any support prompt template (Exercises P1/P2 add their own, e.g. prompts/my_support/)."""
    p = load_prompt(name, version)
    values = {"store_name": STORE_NAME, "facts": FACTS}
    # v1 had the facts typed into the prompt itself, so it has no {{facts}} placeholder
    return p.render(**{k: v for k, v in values.items() if k in p.placeholders})
