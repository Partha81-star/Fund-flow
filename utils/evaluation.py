"""Compare three ways of ranking accounts for review on a later, held-out period."""
import pandas as pd

from utils.fraud_detector import FraudDetector


def evaluate(tx, accounts, truth, holdout_days=30, budget=20):
    cut = tx["timestamp"].max() - pd.Timedelta(days=holdout_days)
    past, later = tx[tx["timestamp"] <= cut], tx[tx["timestamp"] > cut]
    ids = set(accounts["account_id"])
    active = set(later["sender"]) | set(later["receiver"])
    positives = set(truth) & active & ids
    if not positives or past.empty:
        return None

    def both(frame):
        return pd.concat([frame[["sender", "amount"]].rename(columns={"sender": "a"}),
                          frame[["receiver", "amount"]].rename(columns={"receiver": "a"})])

    # Baseline 1: one transfer at a time, largest first.
    single = both(later).groupby("a")["amount"].max()
    # Baseline 2: each account against its own past volume.
    now, before = both(later).groupby("a")["amount"].sum(), both(past).groupby("a")["amount"].sum()
    history = now / (before.reindex(now.index).fillna(0) * holdout_days /
                     max((cut - tx["timestamp"].min()).days, 1) + 1000)
    # Fund Flow: full history plus connected transfers, ranked on accounts active in the period.
    scores = FraudDetector(tx, accounts).detect_fraud()
    graph_rank = [a for a, s in zip(scores["account_id"], scores["fraud_score"]) if a in active and s > 0]

    rankings = {
        "Transaction baseline": [a for a in single.sort_values(ascending=False).index if a in ids],
        "Account-history baseline": [a for a in history.sort_values(ascending=False).index if a in ids],
        "Fund Flow (graph)": graph_rank,
    }
    rows = []
    for name, ranking in rankings.items():
        top = ranking[:budget]
        found = len(positives & set(top))
        rows.append({"Approach": name, "Reviewed": len(top), "True cases found": found,
                     "False escalations": len(top) - found,
                     "Precision": found / len(top) if top else 0.0,
                     "Recall": found / len(positives)})
    return pd.DataFrame(rows), len(positives)
