"""
Life-Event Triggered Product Advisor - POC
Detects recurring education-fee debit patterns in transaction narrations
and surfaces a product recommendation with a confidence score.

No real customer data is used - data/transactions.csv is fully synthetic.
"""
import os
import re
import pandas as pd
from flask import Flask, render_template, jsonify

app = Flask(__name__)

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "transactions.csv")

SCHOOL_KEYWORDS = re.compile(r"(tuition|school fee|education fee|academy fee)", re.IGNORECASE)

RECOMMENDATIONS = {
    "EDUCATION_SIGNAL": {
        "product": "Education Loan / Child Education Recurring Deposit",
        "reason": "Recurring education-related debits detected over multiple months",
    }
}


def detect_life_events():
    df = pd.read_csv(DATA_PATH, parse_dates=["txn_date"])
    results = []

    for cust_id, g in df.groupby("customer_id"):
        school_txns = g[g["narration"].str.contains(SCHOOL_KEYWORDS, na=False)]

        if len(school_txns) == 0:
            results.append({
                "customer_id": cust_id,
                "signal_detected": False,
                "confidence": 0.0,
                "months_observed": 0,
                "recommended_product": None,
                "reason": None,
            })
            continue

        # Confidence heuristic: how many distinct months show the pattern,
        # and how consistent the amount is (low variance => higher confidence)
        school_txns = school_txns.copy()
        school_txns["month"] = school_txns["txn_date"].dt.to_period("M")
        distinct_months = school_txns["month"].nunique()
        amount_std = school_txns["amount"].std(ddof=0) or 0
        amount_mean = school_txns["amount"].mean()
        consistency = max(0.0, 1 - (amount_std / amount_mean if amount_mean else 1))

        month_score = min(distinct_months / 4, 1.0)  # 4+ months = full score
        confidence = round((0.65 * month_score + 0.35 * consistency), 2)

        detected = confidence >= 0.5

        results.append({
            "customer_id": cust_id,
            "signal_detected": bool(detected),
            "confidence": confidence,
            "months_observed": int(distinct_months),
            "recommended_product": RECOMMENDATIONS["EDUCATION_SIGNAL"]["product"] if detected else None,
            "reason": RECOMMENDATIONS["EDUCATION_SIGNAL"]["reason"] if detected else None,
        })

    # Sort: detected signals first, highest confidence first
    results.sort(key=lambda r: (not r["signal_detected"], -r["confidence"]))
    return results


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/signals")
def api_signals():
    return jsonify(detect_life_events())


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
