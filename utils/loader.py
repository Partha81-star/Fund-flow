"""Validate uploaded transfer files (Fund Flow CSV or IBM AMLworld CSV)."""
import pandas as pd

REQUIRED = ["txn_id", "timestamp", "sender", "receiver", "amount", "channel"]
MAX_ROWS = 200_000


def load_transactions(source):
    """Return (transactions, truth). ``truth`` is non-empty only for labelled AMLworld files."""
    df = pd.read_csv(source, nrows=MAX_ROWS + 1)
    if len(df) > MAX_ROWS:
        raise ValueError(f"File has more than {MAX_ROWS:,} rows. Upload a shorter date window.")
    truth = {}
    if {"Timestamp", "Account", "Account.1", "Amount Paid", "Payment Format"} <= set(df.columns):
        sender = df["From Bank"].astype(str) + "-" + df["Account"].astype(str)
        receiver = df["To Bank"].astype(str) + "-" + df["Account.1"].astype(str)
        if "Is Laundering" in df.columns:
            bad = df["Is Laundering"] == 1
            truth = {a: "Laundering (dataset label)" for a in pd.concat([sender[bad], receiver[bad]])}
        df = pd.DataFrame({
            "txn_id": [f"AML{i:07d}" for i in range(len(df))],
            "timestamp": df["Timestamp"], "sender": sender, "receiver": receiver,
            "amount": df["Amount Paid"], "channel": df["Payment Format"],
        })
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    df = df[REQUIRED].copy()
    if df[REQUIRED].isna().any().any():
        raise ValueError("The file has empty values in required columns.")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    if df["timestamp"].isna().any():
        raise ValueError("Some timestamps could not be read. Use YYYY-MM-DD HH:MM.")
    if df["amount"].isna().any() or (df["amount"] <= 0).any():
        raise ValueError("Amounts must be positive numbers.")
    for col in ["txn_id", "sender", "receiver", "channel"]:
        df[col] = df[col].astype(str)
    df = df[df["sender"] != df["receiver"]]
    if df.empty:
        raise ValueError("No transfers between two different accounts were found.")
    return df.sort_values("timestamp", kind="stable").reset_index(drop=True), truth


def derive_accounts(tx):
    """Account table for uploads. External (EXT-) counterparties are not listed."""
    ids = sorted(a for a in set(tx["sender"]) | set(tx["receiver"]) if not a.startswith("EXT-"))
    return pd.DataFrame({"account_id": ids, "holder": "Not provided",
                         "segment": "unknown", "declared_monthly": float("nan")})
