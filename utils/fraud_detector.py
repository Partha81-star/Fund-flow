"""Seven explainable risk signals. Every signal returns the transfer IDs that triggered it."""
from collections import defaultdict
from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from utils.graph_analyzer import find_cycles

WEIGHTS = {
    "Rapid layering": 0.30,
    "Circular flow": 0.35,
    "Structuring": 0.25,
    "Dormant activation": 0.40,
    "Profile mismatch": 0.30,
    "High velocity": 0.30,
    "Amount anomaly": 0.30,
}


@dataclass(frozen=True)
class Config:
    review_threshold: float = 50_000    # structuring threshold (INR)
    layering_minutes: int = 30
    layering_min_amount: float = 25_000
    dormant_days: int = 45
    velocity_count: int = 8             # transfers inside one hour
    velocity_min_value: float = 100_000
    profile_multiple: float = 4.0
    anomaly_min_amount: float = 75_000
    cycle_hours: int = 24
    cycle_max_len: int = 6

    def as_dict(self):
        return asdict(self)


def risk_level(score):
    return "HIGH" if score >= 0.70 else "MEDIUM" if score >= 0.40 else "LOW"


def _by_account(tx, column):
    return {k: g for k, g in tx.groupby(column, sort=False)}


class FraudDetector:
    def __init__(self, transactions, accounts, config=Config()):
        self.tx = transactions.sort_values("timestamp", kind="stable").reset_index(drop=True)
        self.accounts = accounts
        self.config = config
        self._incoming = _by_account(self.tx, "receiver")
        self._outgoing = _by_account(self.tx, "sender")
        self._empty = self.tx.iloc[0:0]
        self.suppressed = {}
        both = pd.concat([self.tx.assign(account=self.tx["sender"]),
                          self.tx.assign(account=self.tx["receiver"])])
        # Each account's full history (both directions), in time order, built once.
        self._history = _by_account(both.sort_values("timestamp", kind="stable"), "account")

    # --- signals: each returns {account_id: set(txn_id)} ---------------------
    def rapid_layering(self, ids):
        cfg, hits = self.config, defaultdict(set)
        window = np.timedelta64(cfg.layering_minutes, "m")
        for a in ids:
            inc, out = self._incoming.get(a), self._outgoing.get(a)
            if inc is None or out is None:
                continue
            inc = inc[inc["amount"] >= cfg.layering_min_amount]
            times = out["timestamp"].to_numpy()
            amounts, txns = out["amount"].to_numpy(), out["txn_id"].to_numpy()
            for t, amount, txn in zip(inc["timestamp"].to_numpy(), inc["amount"], inc["txn_id"]):
                lo = np.searchsorted(times, t, side="right")
                hi = np.searchsorted(times, t + window, side="right")
                moved = amounts[lo:hi].sum()
                if 0.5 * amount <= moved <= 1.1 * amount:
                    hits[a].update([txn, *txns[lo:hi]])
        return hits

    def circular_flow(self, ids):
        hits = defaultdict(set)
        cfg = self.config
        self.cycles = find_cycles(self.tx, cfg.cycle_max_len, cfg.cycle_hours,
                                  cfg.layering_min_amount)
        for cycle in self.cycles:
            for account in cycle["accounts"]:
                hits[account].update(cycle["txn_ids"])
        return hits

    def structuring(self, ids):
        t = self.config.review_threshold
        near = self.tx[(self.tx["amount"] >= 0.9 * t) & (self.tx["amount"] < t)]
        hits = defaultdict(set)
        both = pd.concat([near.assign(account=near["sender"]), near.assign(account=near["receiver"])])
        for a, g in both.sort_values("timestamp").groupby("account"):
            times, txns = g["timestamp"].to_numpy(), g["txn_id"].to_numpy()
            for i in range(len(g)):
                j = np.searchsorted(times, times[i] + np.timedelta64(72, "h"), side="right")
                # A collector receives many; a feeder sends at least two.
                if j - i >= 3:
                    hits[a].update(txns[i:j])
        # Feeders: two or more near-threshold transfers into a flagged collector.
        collectors = set(hits)
        for (s, r), g in near.groupby(["sender", "receiver"]):
            if r in collectors and len(g) >= 2:
                hits[s].update(g["txn_id"])
        return hits

    def dormant_activation(self, ids):
        cfg, hits = self.config, {}
        if self.tx.empty:
            return hits
        start = self.tx["timestamp"].min()
        for a in ids:
            g = self._history.get(a)
            if g is None:
                continue
            gaps = g["timestamp"].diff().fillna(g["timestamp"].iloc[0] - start)
            for pos in np.flatnonzero((gaps >= pd.Timedelta(days=cfg.dormant_days)).to_numpy()):
                first = g["timestamp"].iloc[pos]
                burst = g[(g["timestamp"] >= first) & (g["timestamp"] <= first + pd.Timedelta(hours=48))]
                if len(burst) >= 3 and burst["amount"].sum() >= cfg.velocity_min_value:
                    hits[a] = set(burst["txn_id"])
                    break
        return hits

    def profile_mismatch(self, ids):
        declared = dict(zip(self.accounts["account_id"], self.accounts["declared_monthly"]))
        hits = {}
        for a in ids:
            out, limit = self._outgoing.get(a), declared.get(a, np.nan)
            if out is None or not np.isfinite(limit):
                continue
            rolling = out.set_index("timestamp")["amount"].rolling("30D").sum()
            if rolling.max() > self.config.profile_multiple * limit:
                end = rolling.idxmax()
                window = out[(out["timestamp"] > end - pd.Timedelta(days=30)) & (out["timestamp"] <= end)]
                hits[a] = set(window.nlargest(10, "amount")["txn_id"])
        return hits

    def high_velocity(self, ids):
        cfg, hits = self.config, {}
        for a in ids:
            g = self._history.get(a)
            if g is None or len(g) < cfg.velocity_count:
                continue
            times = g["timestamp"].to_numpy()
            for i in range(len(g) - cfg.velocity_count + 1):
                j = np.searchsorted(times, times[i] + np.timedelta64(1, "h"), side="right")
                if j - i < cfg.velocity_count:
                    continue
                burst = g.iloc[i:j]
                if burst["amount"].sum() < cfg.velocity_min_value:
                    continue
                if self._is_recurring_payout(a, burst):
                    self.suppressed[a] = "Recurring payout to the same payees (payroll-like)"
                    continue
                hits[a] = set(burst["txn_id"])
                break
        return hits

    def _is_recurring_payout(self, account, burst):
        """Lookalike guard: same payees paid in another month (25+ days apart)."""
        out = burst[burst["sender"] == account]
        if len(out) < 0.8 * len(burst):
            return False
        history = self._outgoing[account]
        gap = (history["timestamp"] - out["timestamp"].iloc[0]).abs()
        other_months = set(history.loc[gap >= pd.Timedelta(days=25), "receiver"])
        return out["receiver"].isin(other_months).mean() >= 0.8

    def amount_anomaly(self, ids):
        hits = {}
        for a in ids:
            g = self._history.get(a)
            if g is None or len(g) < 5:
                continue
            median = g["amount"].median()
            mad = (g["amount"] - median).abs().median()
            cut = max(self.config.anomaly_min_amount, median + 10 * mad)
            odd = g[g["amount"] > cut]
            # Repeated large amounts are a normal pattern for that account.
            if 0 < len(odd) <= max(2, 0.2 * len(g)):
                hits[a] = set(odd["txn_id"])
        return hits

    # --- scoring --------------------------------------------------------------
    def detect_fraud(self):
        ids = list(self.accounts["account_id"])
        self.suppressed = {}
        results = {
            "Rapid layering": self.rapid_layering(ids),
            "Circular flow": self.circular_flow(ids),
            "Structuring": self.structuring(ids),
            "Dormant activation": self.dormant_activation(ids),
            "Profile mismatch": self.profile_mismatch(ids),
            "High velocity": self.high_velocity(ids),
            "Amount anomaly": self.amount_anomaly(ids),
        }
        outlier = self.isolation_scores(ids)
        rows = []
        for a in ids:
            evidence = {name: sorted(hit[a]) for name, hit in results.items() if a in hit}
            score = round(min(1.0, sum(WEIGHTS[n] for n in evidence)), 2)
            inc, out = self._incoming.get(a, self._empty), self._outgoing.get(a, self._empty)
            rows.append({
                "account_id": a, "fraud_score": score, "risk_level": risk_level(score),
                "patterns": list(evidence), "evidence": evidence,
                "outlier_score": outlier.get(a, 0.0),
                "transaction_count": len(inc) + len(out),
                "money_in": float(inc["amount"].sum()), "money_out": float(out["amount"].sum()),
            })
        columns = ["account_id", "fraud_score", "risk_level", "patterns", "evidence",
                   "outlier_score", "transaction_count", "money_in", "money_out"]
        frame = pd.DataFrame(rows, columns=columns)
        return frame.sort_values(["fraud_score", "outlier_score"], ascending=False,
                                 kind="stable").reset_index(drop=True)

    def isolation_scores(self, ids):
        """Unsupervised behaviour outlier score (0-1). Used to break ties, not to flag."""
        if len(ids) < 10:
            return {}
        features = []
        for a in ids:
            inc, out = self._incoming.get(a, self._empty), self._outgoing.get(a, self._empty)
            features.append([
                np.log1p(inc["amount"].sum()), np.log1p(out["amount"].sum()),
                np.log1p(inc["amount"].max() if len(inc) else 0),
                len(inc), len(out), inc["sender"].nunique(), out["receiver"].nunique(),
            ])
        model = IsolationForest(n_estimators=100, random_state=42).fit(features)
        raw = -model.score_samples(features)
        scaled = (raw - raw.min()) / (raw.max() - raw.min() or 1)
        return dict(zip(ids, scaled.round(3)))
