"""Generate the shared synthetic dataset used by both the Databricks bundle and the local DuckDB variant.

Run:  python data/make_data.py        (writes customers.csv and support_tickets.csv next to this file)
Deterministic: fixed seed, so the committed CSVs are reproducible.
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

SEED = 42
N_CUSTOMERS = 400
HERE = Path(__file__).resolve().parent

TEMPLATES = {
    "billing": [
        "I was charged twice for {product} this month, please refund the extra payment.",
        "My invoice for {product} is wrong, the amount does not match my plan.",
        "Why did the price of {product} go up without any notice?",
    ],
    "technical": [
        "{product} keeps crashing when I try to export a report. This is blocking my team.",
        "Login to {product} fails with an error after the last update. Very frustrating.",
        "The dashboard in {product} loads very slowly, almost a minute for each page.",
    ],
    "account": [
        "I cannot change the email address on my {product} account.",
        "Please add my colleague to our {product} workspace, thanks.",
    ],
    "cancellation": [
        "I want to cancel {product} and delete all my data. Honestly the service has been disappointing.",
        "We are moving to a competitor, please close our {product} subscription at the end of the month.",
    ],
    "praise": [
        "Thanks for the quick help with {product}, the support team was excellent.",
        "I love how easy {product} is to use now. Great work on the latest release.",
    ],
}
PRODUCTS = ["Pro Analytics", "Data Connect", "Insight Suite", "Team Workspace"]


def make_customers(rng: random.Random) -> list[dict]:
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        tenure = rng.randint(1, 72)
        contract = rng.choices(["month-to-month", "one-year", "two-year"], weights=[5, 3, 2])[0]
        monthly = round(rng.uniform(20, 150), 2)
        support_calls = rng.randint(0, 8)
        # Churn is more likely for short tenure, month-to-month, many support calls, high price.
        score = (
            -0.04 * tenure
            + (0.9 if contract == "month-to-month" else -0.5 if contract == "two-year" else 0.0)
            + 0.25 * support_calls
            + 0.01 * (monthly - 80)
            + rng.gauss(0, 0.6)
        )
        churned = int(score > 0.6)
        rows.append(
            {
                "customer_id": f"C{i:05d}",
                "tenure_months": tenure,
                "contract_type": contract,
                "monthly_charges": monthly,
                "support_calls": support_calls,
                "churned": churned,
            }
        )
    return rows


def make_tickets(rng: random.Random, customers: list[dict]) -> list[dict]:
    rows = []
    categories = list(TEMPLATES)
    for i in range(1, 301):
        cat = rng.choices(categories, weights=[3, 3, 2, 2, 1])[0]
        text = rng.choice(TEMPLATES[cat]).format(product=rng.choice(PRODUCTS))
        cust = rng.choice(customers)["customer_id"]
        day = rng.randint(1, 28)
        rows.append(
            {
                "ticket_id": f"T{i:05d}",
                "customer_id": cust,
                "created_at": f"2026-11-{day:02d}",
                "text": text,
                "true_category": cat,  # handy for checking classifier output; not used by the models
            }
        )
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    customers = make_customers(rng)
    tickets = make_tickets(rng, customers)
    write_csv(HERE / "customers.csv", customers)
    write_csv(HERE / "support_tickets.csv", tickets)
    print(f"wrote {len(customers)} customers and {len(tickets)} tickets to {HERE}")


if __name__ == "__main__":
    main()
