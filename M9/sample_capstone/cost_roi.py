"""Cost per month and a simple ROI case for the sample's partner (M9.10), with the M8.10 method:
    model calls (tokens from the replay, real prices) + hosting share + tracing + 20% buffer
    ROI = counsellor hours saved x their cost, against running cost; payback = setup / net saving.
Assumptions are written out so the stakeholder can change them. Outcome uplift (more students joining) is shown
only as an IF: it is metric M6, measured after handover.

    python3 sample_capstone/cost_roi.py
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "shared")]
from sample_capstone.excellent.platform import Platform   # noqa: E402
from sample_capstone.system import CASE                    # noqa: E402

RS = 93.0
HOSTING_RS = 600.0       # this partner's share of one small Container App + registry (M8.10's small-customer figure; VERIFY)
SETUP_RS = 40_000        # one-off: handover support, WhatsApp number setup, staff training (assumption to agree)
ASSUME = {"minutes_saved_per_enquiry": 6, "share_handled_without_counsellor": 0.6, "counsellor_rs_per_hour": 250,
          "avg_fee_rs": 12_000}


def langfuse_rs(units):
    if units <= 50_000:
        return 0.0
    return (29 + math.ceil(max(0, units - 100_000) / 100_000) * 8) * RS


def main():
    e = CASE.load().table("enquiries")
    per_month = len(e) / 2                                   # 300 in 60 days
    p = Platform()
    rs = [p.handle(x["message"], x["contact_code"])["cost_rs"] for x in e]
    per_enquiry = sum(rs) / len(rs)
    lines = {"model calls": per_month * per_enquiry, "hosting": HOSTING_RS, "tracing (Langfuse)": langfuse_rs(per_month * 4)}
    lines["buffer (20%)"] = sum(lines.values()) * 0.20
    total = sum(lines.values())
    hours = per_month * ASSUME["share_handled_without_counsellor"] * ASSUME["minutes_saved_per_enquiry"] / 60
    saving = hours * ASSUME["counsellor_rs_per_hour"]
    net = saving - total
    out = {
        "enquiries a month": round(per_month),
        "model cost per enquiry (Rs, measured)": round(per_enquiry, 5),
        **{f"monthly: {k} (Rs)": round(v, 2) for k, v in lines.items()},
        "monthly total (Rs)": round(total),
        "counsellor hours saved a month": round(hours, 1),
        "saving (Rs a month)": round(saving),
        "net (Rs a month)": round(net),
        "payback on Rs 40,000 setup (months)": round(SETUP_RS / net, 1) if net > 0 else "never",
        "IF M6 is met (13% -> 18% join): extra students a month": round(per_month * 0.05, 1),
        "... their fees a month (Rs, at Rs 12,000 average)": round(per_month * 0.05 * ASSUME["avg_fee_rs"]),
    }
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1))
    else:
        for k, v in out.items():
            print(f"{k:56} {v}")
        print("\nAssumptions to agree with the director:", json.dumps(ASSUME))


if __name__ == "__main__":
    main()
