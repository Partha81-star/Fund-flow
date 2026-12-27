"""Group flagged accounts into cases, plan holds, export drafts and keep an audit trail."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import networkx as nx

from utils.graph_analyzer import trace_funds

DECISIONS = ["Escalate", "Dismiss", "Request context"]


def build_cases(tx, scores):
    """One case per connected group of flagged accounts, linked by their evidence transfers."""
    flagged = scores[scores["risk_level"] != "LOW"]
    if flagged.empty:
        return []
    by_id = flagged.set_index("account_id")
    evidence = {t for ev in flagged["evidence"] for ids in ev.values() for t in ids}
    links = tx[tx["txn_id"].isin(evidence)]
    graph = nx.Graph()
    graph.add_nodes_from(by_id.index)
    graph.add_edges_from((r.sender, r.receiver) for r in links.itertuples()
                         if r.sender in by_id.index and r.receiver in by_id.index)
    cases = []
    for members in nx.connected_components(graph):
        rows = by_id.loc[sorted(members)]
        ids = {t for ev in rows["evidence"] for v in ev.values() for t in v}
        transfers = tx[tx["txn_id"].isin(ids)].sort_values("timestamp")
        if transfers.empty:
            continue
        score = float(rows["fraud_score"].max())
        cases.append({
            "accounts": sorted(members),
            "score": score,
            "level": "HIGH" if score >= 0.7 else "MEDIUM",
            "signals": sorted({p for ps in rows["patterns"] for p in ps}),
            "transfers": transfers,
            "value": float(transfers["amount"].sum()),
        })
    cases.sort(key=lambda c: (c["score"], len(c["accounts"]), c["value"]), reverse=True)
    for number, case in enumerate(cases, 1):
        # Stable ID from membership, so decisions survive re-ranking.
        digest = hashlib.sha1("|".join(case["accounts"]).encode()).hexdigest()[:8].upper()
        case["case_id"], case["rank"] = f"CASE-{digest}", number
    return cases


def likely_source_transfer(case):
    """The largest of the earliest evidence transfers: a sensible default to trace from."""
    t = case["transfers"]
    early = t[t["timestamp"] <= t["timestamp"].iloc[0] + (t["timestamp"].iloc[-1] - t["timestamp"].iloc[0]) / 2]
    return early.loc[early["amount"].idxmax(), "txn_id"]


def hold_plan(tx, txn_id):
    """Hold only the traced amount in each account, not the whole balance."""
    trail, holdings, external = trace_funds(tx, txn_id)
    plan = [{"account_id": a, "hold_amount": v} for a, v in sorted(holdings.items(), key=lambda x: -x[1])]
    return trail, plan, external


def draft_report(case, decision=None, mask=lambda x: x):
    return {
        "report_type": "Draft case report to support STR filing (requires human review)",
        "case_id": case["case_id"],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "risk_level": case["level"],
        "score": case["score"],
        "accounts": [mask(a) for a in case["accounts"]],
        "signals": case["signals"],
        "evidence": [
            {"txn_id": r.txn_id, "time": r.timestamp.isoformat(), "from": mask(r.sender),
             "to": mask(r.receiver), "amount_inr": r.amount, "channel": r.channel}
            for r in case["transfers"].itertuples()
        ],
        "analyst_decision": decision,
        "limitations": "Covers only the data supplied. A flag is a lead to review, not proof of fraud.",
    }


class AuditLog:
    """Append-only, hash-chained decision log. Editing any past line breaks the chain."""

    def __init__(self, path="data/audit_log.jsonl"):
        self.path = Path(path)

    def entries(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]

    @staticmethod
    def _digest(entry):
        body = {k: v for k, v in entry.items() if k != "hash"}
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

    @classmethod
    def make_entry(cls, case_id, decision, reason, analyst, previous):
        """Validate a decision and chain it to the previous hash, without storing it."""
        if decision not in DECISIONS:
            raise ValueError(f"Unknown decision: {decision}")
        if decision == "Dismiss" and not reason.strip():
            raise ValueError("Give a reason when dismissing an alert.")
        entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "case_id": case_id, "decision": decision, "reason": reason.strip(),
                 "analyst": analyst.strip() or "analyst",
                 "previous": previous}
        entry["hash"] = cls._digest(entry)
        return entry

    @classmethod
    def verify_chain(cls, entries):
        previous = "0" * 64
        try:
            for entry in entries:
                if entry["previous"] != previous or entry["hash"] != cls._digest(entry):
                    return False
                previous = entry["hash"]
        except (ValueError, KeyError, TypeError):
            return False
        return True

    def record(self, case_id, decision, reason, analyst):
        history = self.entries()
        previous = history[-1]["hash"] if history else "0" * 64
        entry = self.make_entry(case_id, decision, reason, analyst, previous)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
        return entry

    def verify(self):
        try:
            return self.verify_chain(self.entries())
        except ValueError:
            return False
