"""Rule-based case assistant. It answers only from the loaded data; no external AI service."""
import re

from utils.fraud_detector import WEIGHTS

HELP = ("Try: `how many high risk`, `top accounts`, `explain ACC00012`, `list cases`, "
        "`common signals`, `how is the score calculated`.")


class FraudDetectionChatbot:
    def get_response(self, question, context):
        q = question.lower()
        scores, cases, mask = context["scores"], context["cases"], context["mask"]
        match = re.search(r"acc\d+", q)
        if match:
            account = match.group().upper()
            row = scores[scores["account_id"] == account]
            if row.empty:
                return f"{account} is not in the loaded data."
            row = row.iloc[0]
            if not row["patterns"]:
                return f"{mask(account)} triggered no risk signal."
            lines = [f"**{mask(account)}** scores **{row['fraud_score']:.2f}** ({row['risk_level']}):"]
            lines += [f"- {name} (+{WEIGHTS[name]:.2f}), {len(ids)} transfer(s)"
                      for name, ids in row["evidence"].items()]
            return "\n".join(lines)
        if "score" in q or "calculat" in q or "weight" in q:
            table = "\n".join(f"- {k}: {v:.2f}" for k, v in WEIGHTS.items())
            return f"Triggered weights are added and capped at 1. HIGH ≥ 0.70, MEDIUM ≥ 0.40.\n{table}"
        if "case" in q:
            if not cases:
                return "No open cases."
            return "\n".join(f"- {c['case_id']}: {c['level']}, {len(c['accounts'])} account(s), "
                             f"{', '.join(c['signals'])}" for c in cases[:8])
        if "signal" in q or "pattern" in q:
            counts = scores["patterns"].explode().value_counts()
            return "\n".join(f"- {name}: {n} account(s)" for name, n in counts.items()) or "No signals."
        if "top" in q or "risky" in q:
            return "\n".join(f"- {mask(r.account_id)}: {r.fraud_score:.2f}"
                             for r in scores.head(5).itertuples())
        if "high" in q or "alert" in q or "how many" in q:
            levels = scores["risk_level"].value_counts()
            return (f"{levels.get('HIGH', 0)} HIGH and {levels.get('MEDIUM', 0)} MEDIUM accounts, "
                    f"grouped into {len(cases)} case(s).")
        return HELP
