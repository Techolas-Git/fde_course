import json
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import calendar_client
import store

app = FastAPI(title="Periyar Pumps leave bot")


class Ask(BaseModel):
    employee_id: str
    question: str


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ask")
def ask(body: Ask):
    emp = store.find_employee(body.employee_id)
    if not emp:
        raise HTTPException(404, "unknown employee")
    print("request from", json.dumps(emp))
    bal = store.balance(emp)
    hols = calendar_client.upcoming_holidays(emp["location"])
    q = body.question.lower()
    if "holiday" in q:
        reply = "Next holidays: " + ", ".join(f"{n} ({d})" for d, n in hols)
    elif "sick" in q:
        reply = f"You have {bal['sick']:g} sick leave days left this year."
    else:
        reply = f"You have {bal['casual']:g} casual leave days left this year."
        if hols:
            reply += f" Tip: {hols[0][1]} is on {hols[0][0]}."
    with open("audit.log", "a") as f:
        f.write(f"{time.time()} {body.employee_id} {body.question}\n")
    return {"reply": reply}
