"""Make the M6.06+ HR course data: 12 short policy documents (Markdown) with access labels, versions,
departments and locations, plus 3 test accounts and the 20-question retrieval set.

Everything is course-made: Nilaveli Softworks and all names, numbers and forms are fictional.
Run from the M6 folder:  python3 tools/make_hr_corpus.py
"""
import json, os

OUT = "data/hr_corpus"

DOCS = {
"leave_policy_v3.2.md": dict(title="Leave Policy", version="3.2", effective="2026-04-01", status="current",
    type="policy", access=["all"], department=None, location=None, language="en", text="""
# Leave Policy (v3.2)
Effective from 1 April 2026. Applies to all permanent employees of Nilaveli Softworks. Contract staff follow their contract.

## 1. Leave types and entitlement
The leave year runs from 1 April to 31 March.

| Leave type | Days per year | Carry forward | Notice needed |
|---|---|---|---|
| Casual leave (CL) | 12 | No | 1 working day |
| Sick leave (SL) | 10 | Up to 20 days | Inform by 10 am |
| Earned leave (EL) | 18 | Up to 45 days | 3 working days |
| Bereavement leave | 5 | No | None |

Sick leave of more than 2 consecutive days needs a medical certificate from a registered doctor. Earned leave can be encashed only when you leave the company.

## 2. Applying for leave
Apply in People Hub before the leave starts, except for sick leave and bereavement leave. Your reporting manager approves or rejects the request within 2 working days. If the manager does not respond in 2 working days, the request goes to the department head. Leave taken without approval is marked as loss of pay (LOP).

If People Hub is down, fill in the paper Leave Application Form (Form HR-07) and hand it to your manager. HR enters it into People Hub within 3 working days.

## 3. Maternity and paternity leave
Women employees get 26 weeks of paid maternity leave for the first two children and 12 weeks for a third child. Paternity leave is 10 working days, taken within 3 months of the child's birth or adoption. Apply at least 8 weeks before the expected date using Form HR-09.

## 4. Leave during probation
During the 6-month probation period you earn 1 day of casual leave for each completed month. Earned leave starts after you are confirmed. Sick leave is available from day one. Probation can be extended by up to 3 months if you are on leave for more than 15 working days during probation.

## 5. Leave for permanent staff
Confirmed (permanent) employees get the full yearly entitlement from the table in section 1 on 1 April, pro-rated in their first year after confirmation. Up to 5 days of earned leave can be joined to a public holiday without extra approval.

## 6. Compensatory off
If you work on a weekend or public holiday with your manager's written approval, you get one compensatory off (comp-off) day. Comp-off must be used within 60 days or it lapses. Comp-off cannot be encashed.

## 7. Sabbatical
After 5 years of service you can ask for an unpaid sabbatical of up to 6 months for study or family care. The department head and HR head must both approve it.
"""),
"leave_policy_v3.1.md": dict(title="Leave Policy", version="3.1", effective="2025-04-01", status="superseded",
    type="policy", access=["all"], department=None, location=None, language="en", text="""
# Leave Policy (v3.1, replaced on 1 April 2026)
Effective from 1 April 2025 to 31 March 2026.

## 1. Leave types and entitlement
| Leave type | Days per year | Carry forward | Notice needed |
|---|---|---|---|
| Casual leave (CL) | 10 | No | 1 working day |
| Sick leave (SL) | 8 | Up to 16 days | Inform by 10 am |
| Earned leave (EL) | 15 | Up to 30 days | 5 working days |

Sick leave of more than 3 consecutive days needs a medical certificate.

## 2. Applying for leave
Email your manager and HR at least 3 working days before the leave. Your manager replies within 3 working days.

## 3. Leave during probation
Employees on probation get no casual leave in the first 3 months.
"""),
"travel_policy_v3.2.md": dict(title="Travel and Reimbursement Policy", version="3.2", effective="2026-04-01", status="current",
    type="policy", access=["all"], department=None, location=None, language="en", text="""
# Travel and Reimbursement Policy (v3.2)
Effective from 1 April 2026. Covers business travel and day-to-day expense claims.

## 1. Who approves travel
Your reporting manager approves domestic travel. International travel needs the department head and the finance head. Book through the travel desk at least 7 days ahead.

## 2. Daily allowance by city class
| City class | Examples | Daily allowance | Hotel limit per night |
|---|---|---|---|
| Metro | Bengaluru, Mumbai, Delhi | Rs 2,500 | Rs 6,000 |
| Tier 2 | Kochi, Coimbatore, Pune | Rs 1,800 | Rs 4,000 |
| Tier 3 | All other towns | Rs 1,200 | Rs 2,500 |

The daily allowance covers food and local transport for each full day away. For a half day (less than 12 hours away) you get half the daily allowance.

## 3. Local travel and claims
Use of your own car for work trips is paid at Rs 12 per km; a two-wheeler at Rs 6 per km. Submit claims in People Hub within 30 days of the expense with a photo of every receipt. If People Hub is down, use the paper Expense Reimbursement Claim (Form FN-03). Approved claims are paid with the next salary if approved before the 20th of the month.

## 4. What is not reimbursed
Alcohol, fines (including traffic fines), personal entertainment and upgrades to a higher travel class without approval are not reimbursed.

## 5. Advances and lost receipts
For trips longer than 3 days you can ask for an advance of up to 75% of the expected cost; settle it within 15 days of returning. If a receipt is lost, fill in a self-declaration in People Hub, limited to Rs 500 per claim and Rs 2,000 per year.
"""),
"wfh_conduct_v3.2.md": dict(title="Work from Home and Conduct", version="3.2", effective="2026-04-01", status="current",
    type="policy", access=["all"], department=None, location=None, language="en", text="""
# Work from Home and Code of Conduct (v3.2)

## 1. Who can work from home
Confirmed employees can work from home up to 2 days a week, with their manager's approval in People Hub. Employees on probation work from the office unless HR approves an exception for health reasons.

## 2. Core hours
Core hours are 10:30 am to 4:30 pm IST. Be reachable on chat and phone during core hours.

## 3. Equipment and security
Use only the company laptop for work and connect through the company VPN. Report a lost laptop to IT within 2 hours.

## 4. Code of conduct
Treat colleagues and clients with respect. Declare any conflict of interest to HR. Gifts from clients worth more than Rs 2,000 must be declared. Never share client data outside the project team.

## 5. Grievances
Raise a grievance with the Grievance Committee through People Hub or by email to grievance@nilaveli.example. The committee replies within 7 working days.
"""),
"payroll_tax_faq.md": dict(title="Payroll and Tax FAQ", version="2026", effective="2026-04-01", status="current",
    type="faq", access=["all"], department=None, location=None, language="en", text="""
# Payroll and Tax FAQ (2026-27)

## 1. Salary credit date
Salary is credited on the last working day of each month. Payslips are in People Hub from the 1st of the next month.

## 2. Joining mid-year: Form 12B
If you joined during the financial year, submit Form 12B with your salary and tax deducted by your previous employer, so payroll can deduct the right tax. Upload it in People Hub within 30 days of joining.

## 3. Leave Travel Allowance (LTA)
LTA is tax-free for two journeys in a block of four calendar years (the current block is 2026-2029). Claim LTA with the tickets in People Hub before 15 February. Only travel within India counts, by the shortest route.

## 4. Investment proofs
Submit proofs for tax-saving investments (80C, health insurance under 80D, home loan interest) between 1 and 31 January. Without proofs, payroll deducts tax as if there were no investments.

## 5. Provident Fund
12% of basic salary goes to your Provident Fund (PF) account each month, and the company adds the same amount. Your UAN is on your payslip.
"""),
"salary_bands_2026.md": dict(title="Salary Bands and Increments", version="2026", effective="2026-04-01", status="current",
    type="policy", access=["manager", "hr"], department=None, location=None, language="en", text="""
# Salary Bands and Increments 2026 (CONFIDENTIAL: managers and HR only)

## 1. Salary bands
| Level | Title | Band (Rs lakh per year) |
|---|---|---|
| L1 | Associate Engineer | 4.5 - 7.0 |
| L2 | Engineer | 7.0 - 11.0 |
| L3 | Senior Engineer | 11.0 - 18.0 |
| L4 | Lead | 18.0 - 28.0 |
| L5 | Manager | 26.0 - 40.0 |

## 2. Increment matrix
Rating 5 gets 12-15%, rating 4 gets 8-11%, rating 3 gets 5-7%, ratings 1-2 get no increment. Increments are paid from 1 July.

## 3. Offers above the band
An offer above the top of a band needs the HR head's written approval and a note on why.
"""),
"performance_review_guide.md": dict(title="Performance Review Guide for Managers", version="2026", effective="2026-04-01", status="current",
    type="guide", access=["manager", "hr"], department=None, location=None, language="en", text="""
# Performance Review Guide for Managers (managers and HR only)

## 1. Rating scale
Ratings run from 1 (does not meet expectations) to 5 (far exceeds). No more than 15% of a team can be rated 5.

## 2. Performance Improvement Plan (PIP)
A PIP lasts 60 days, has 3 to 5 measurable goals, and has a review meeting every 2 weeks. Inform HR before starting a PIP. An employee on a PIP cannot be promoted in that cycle.

## 3. Calibration
Managers meet in the calibration meeting in May to compare ratings across teams before they are final.
"""),
"disciplinary_investigations.md": dict(title="Disciplinary and Investigation Procedure", version="2026", effective="2026-04-01", status="current",
    type="procedure", access=["hr"], department=None, location=None, language="en", text="""
# Disciplinary and Investigation Procedure (HR only)

## 1. Opening an investigation
Only HR opens an investigation, after a written complaint. The employee is told in writing within 3 working days, and the complainant's name is kept confidential.

## 2. Internal Committee (POSH)
Complaints of sexual harassment go to the Internal Committee under the POSH Act. The inquiry must finish within 90 days. Committee records are kept for 7 years and never shared with managers.

## 3. Outcomes
Outcomes are: no action, a written warning, suspension, or termination. Every outcome needs sign-off from the HR head and one director.
"""),
"engineering_oncall_allowance.md": dict(title="Engineering On-call Allowance", version="2026", effective="2026-04-01", status="current",
    type="policy", access=["dept:Engineering", "hr"], department="Engineering", location=None, language="en", text="""
# Engineering On-call Allowance (Engineering department)

## 1. Who is eligible
Engineers on the production on-call roster for client systems. Your team lead adds you to the roster each month.

## 2. Allowance
Rs 1,500 for each weekend day or public holiday on call, and Rs 500 for each weekday night on call. If you are called in and work more than 4 hours, you also get a comp-off day.

## 3. Claiming
Claim the allowance with Form ENG-04 in People Hub by the 5th of the next month. Your team lead approves it.
"""),
"sales_incentive_plan.md": dict(title="Sales Incentive Plan", version="2026", effective="2026-04-01", status="current",
    type="policy", access=["dept:Sales", "hr"], department="Sales", location=None, language="en", text="""
# Sales Incentive Plan 2026 (Sales department)

## 1. Quarterly incentive
Account managers earn 4% of new contract value signed in the quarter, paid with the salary of the month after the quarter ends.

## 2. Accelerator
Above 120% of the quarterly target, the rate rises to 6% on the extra amount.

## 3. Clawback
If a client cancels within 90 days, the incentive for that contract is recovered from the next payout.
"""),
"kochi_office_guide.md": dict(title="Kochi Office Guide", version="2026", effective="2026-04-01", status="current",
    type="guide", access=["all"], department=None, location="Kochi", language="en", text="""
# Kochi Office Guide (Infopark Phase 2, Kakkanad)

## 1. Getting here
The company shuttle leaves Vyttila hub at 8:15 am and 9:00 am and returns at 6:00 pm and 7:00 pm. Two-wheeler parking is free in basement 1; car parking needs a pass from the admin desk.

## 2. Canteen
The canteen serves lunch from 12:30 pm to 2:30 pm. Meals are subsidised: Rs 60 for a full meal.

## 3. Holidays 2026 (Kochi)
Kochi follows Kerala holidays: Onam (2 days), Vishu, Christmas, Bakrid and others: 12 days in all, published by HR every March.
"""),
"tvm_office_guide.md": dict(title="Thiruvananthapuram Office Guide", version="2026", effective="2026-04-01", status="current",
    type="guide", access=["all"], department=None, location="Thiruvananthapuram", language="en", text="""
# Thiruvananthapuram Office Guide (Technopark Phase 3)

## 1. Getting here
The company shuttle leaves Kazhakkoottam junction at 8:30 am and returns at 6:15 pm. Parking is free for staff in the Technopark multi-level car park.

## 2. Canteen
Lunch is served from 12:30 pm to 2:00 pm. A full meal costs Rs 50.

## 3. Holidays 2026 (Thiruvananthapuram)
The same 12 Kerala holidays as Kochi, plus Attukal Pongala as a restricted holiday.
"""),
}

USERS = {
    "anu":   {"name": "Anu (employee, Engineering, Kochi)", "groups": ["all", "dept:Engineering"], "department": "Engineering", "location": "Kochi"},
    "rahul": {"name": "Rahul (manager, Engineering, Kochi)", "groups": ["all", "manager", "dept:Engineering"], "department": "Engineering", "location": "Kochi"},
    "meera": {"name": "Meera (HR, Thiruvananthapuram)", "groups": ["all", "hr", "dept:HR"], "department": "HR", "location": "Thiruvananthapuram"},
}

# 20 questions; "gold" = the doc and section number that holds the answer
RETRIEVAL_20 = [
    # plain questions
    ("How many casual leave days do I get in a year?", "leave_policy_v3.2.md", 1),
    ("How long is paternity leave?", "leave_policy_v3.2.md", 3),
    ("How many days a week can I work from home?", "wfh_conduct_v3.2.md", 1),
    ("What is the hotel limit per night in a metro city?", "travel_policy_v3.2.md", 2),
    ("How long does the grievance committee take to reply?", "wfh_conduct_v3.2.md", 5),
    ("When is salary credited?", "payroll_tax_faq.md", 1),
    # exact codes, short forms and names (keyword search is good at these)
    ("Where do I get Form HR-07?", "leave_policy_v3.2.md", 2),
    ("What is FN-03?", "travel_policy_v3.2.md", 3),
    ("What is Form 12B for?", "payroll_tax_faq.md", 2),
    ("LTA rules?", "payroll_tax_faq.md", 3),
    ("Last date for 80C proofs?", "payroll_tax_faq.md", 4),
    ("What time is the shuttle from Vyttila?", "kochi_office_guide.md", 1),
    # paraphrases: the question uses different words from the policy (vector search and rerankers help)
    ("When do I need a doctor's note for being unwell?", "leave_policy_v3.2.md", 1),
    ("How much do I get per km for my bike?", "travel_policy_v3.2.md", 3),
    ("My boss hasn't replied to my holiday request. What now?", "leave_policy_v3.2.md", 2),
    ("I'm new and still on trial period. Can I take a day off?", "leave_policy_v3.2.md", 4),
    ("Will the company pay my speeding challan?", "travel_policy_v3.2.md", 4),
    ("My work laptop got stolen. What should I do?", "wfh_conduct_v3.2.md", 3),
    ("I worked on Sunday. Do I get a day back?", "leave_policy_v3.2.md", 6),
    ("How much does food cost at the Kakkanad office?", "kochi_office_guide.md", 2),
]

FOLLOWUPS_10 = [
    (["How many casual leave days do I get in a year?"], "And sick leave?", "leave_policy_v3.2.md", 1),
    (["What is the hotel limit per night in a metro city?"], "what about tier 2?", "travel_policy_v3.2.md", 2),
    (["How much do I get per km for my car?"], "and for a bike?", "travel_policy_v3.2.md", 3),
    (["Where do I get Form HR-07?"], "Who enters it into the portal?", "leave_policy_v3.2.md", 2),
    (["What time is the shuttle from Vyttila?"], "And when does it come back?", "kochi_office_guide.md", 1),
    (["How many days a week can I work from home?"], "What about during probation?", "wfh_conduct_v3.2.md", 1),
    (["What is Form 12B for?"], "By when do I upload it?", "payroll_tax_faq.md", 2),
    (["How long is paternity leave?"], "and maternity?", "leave_policy_v3.2.md", 3),
    (["Are traffic fines reimbursed?"], "what about alcohol?", "travel_policy_v3.2.md", 4),
    (["How much does food cost at the Kakkanad office?"], "And at Technopark?", "tvm_office_guide.md", 2),
]

MANGLISH_6 = [
    ("casual leave ethra divasam kittum?", "leave_policy_v3.2.md", 1),
    ("veettil ninnu pani cheyyamo, aazhchayil ethra divasam?", "wfh_conduct_v3.2.md", 1),
    ("bike km ethra panam kittum?", "travel_policy_v3.2.md", 3),
    ("അസുഖം അവധി ഡോക്ടർ സർട്ടിഫിക്കറ്റ് വേണോ?", "leave_policy_v3.2.md", 1),
    ("LTA eppol claim cheyyanam?", "payroll_tax_faq.md", 3),
    ("Kakkanad canteenil oonu ethrayanu?", "kochi_office_guide.md", 2),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = {}
    for name, d in DOCS.items():
        open(os.path.join(OUT, name), "w").write(d["text"].strip() + "\n")
        manifest[name] = {k: v for k, v in d.items() if k != "text"}
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    json.dump(USERS, open(os.path.join(OUT, "users.json"), "w"), indent=1)
    os.makedirs("data/hr_eval", exist_ok=True)
    kinds = ["plain"] * 6 + ["code"] * 6 + ["paraphrase"] * 8
    json.dump([{"q": q, "doc": doc, "section": s, "kind": k} for (q, doc, s), k in zip(RETRIEVAL_20, kinds)],
              open("data/hr_eval/retrieval_20.json", "w"), indent=1)
    json.dump([{"history": h, "q": q, "doc": d, "section": n} for h, q, d, n in FOLLOWUPS_10],
              open("data/hr_eval/followups_10.json", "w"), indent=1)
    json.dump([{"q": q, "doc": d, "section": n} for q, d, n in MANGLISH_6],
              open("data/hr_eval/manglish_6.json", "w"), indent=1, ensure_ascii=False)
    print(f"wrote {len(DOCS)} documents, manifest, {len(USERS)} users, {len(RETRIEVAL_20)} retrieval questions")


if __name__ == "__main__":
    main()
