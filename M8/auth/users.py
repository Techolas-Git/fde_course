"""The app's own user directory: who exists and which groups they're in. Groups come from HERE (server side),
never from the request. The identity provider proves WHO you are (authentication); this decides WHAT you may
see (authorisation)."""
USERS = {
    "anu@nilaveli.example": {"name": "Anu (employee, Engineering, Kochi)", "groups": ["all", "dept:Engineering"]},
    "rahul@nilaveli.example": {"name": "Rahul (manager, Engineering, Kochi)", "groups": ["all", "manager", "dept:Engineering"]},
    "meera@nilaveli.example": {"name": "Meera (HR, Thiruvananthapuram)", "groups": ["all", "hr", "dept:HR"]},
}
PASSWORDS = {u: "course-password" for u in USERS}   # course IdP only; real launches use Google/Microsoft sign-in


def lookup(email):
    return USERS.get((email or "").lower())
