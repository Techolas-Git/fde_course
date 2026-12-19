"""S1 starter: write a Pydantic model for a CLINIC appointment (not a restaurant booking).

Fields: patient_name (optional text), phone (optional, 10-digit Indian mobile, digits only;
accept "+91 98470 12345" and clean it), date (optional date), time (optional time),
reason (one of: checkup, cleaning, toothache, other), language (en / ml / manglish).
Extra keys must be rejected. Run this file: all 6 checks must print PASS.
"""
from datetime import date as Date, time as Time   # see the hint: why the aliases?
from typing import Optional

from pydantic import BaseModel, ValidationError

# TODO: Reason and Lang Enums, then the Appointment model


class Appointment(BaseModel):
    pass


CASES = [
    ({"patient_name": "Fathima", "phone": "+91 98470 12345", "date": "2026-12-16", "time": "10:30",
      "reason": "checkup", "language": "en"}, True),
    ({"phone": "98470", "reason": "checkup", "language": "en"}, False),             # phone too short
    ({"reason": "root canal", "language": "en"}, False),                             # not an allowed reason
    ({"reason": "toothache", "language": "manglish", "doctor": "Arun"}, False),      # extra key
    ({"time": "half past ten", "reason": "other", "language": "en"}, False),         # not a time
    ({"reason": "cleaning", "language": "ml"}, True),                                # missing details are null
]

if __name__ == "__main__":
    for data, should_pass in CASES:
        try:
            Appointment.model_validate(data)
            ok = should_pass
        except ValidationError:
            ok = not should_pass
        print("PASS" if ok else "FAIL", data)
