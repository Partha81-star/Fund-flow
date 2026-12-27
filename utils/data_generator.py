"""Seeded synthetic bank data with injected laundering patterns and legitimate lookalikes.

The returned ``truth`` mapping (account -> typology) exists only so evaluation can
score the engine. No detector reads it.
"""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from faker import Faker

END_DATE = datetime(2026, 12, 20, 23, 59)
CHANNELS = ["UPI", "IMPS", "NEFT", "RTGS"]


def generate_sample_data(n_accounts=300, n_background=5000, days=90, seed=42):
    rng = np.random.default_rng(seed)
    fake = Faker("en_IN")
    Faker.seed(seed)
    start = END_DATE - timedelta(days=days)

    ids = [f"ACC{i:05d}" for i in range(1, n_accounts + 1)]
    n_merchants, n_employers = max(3, n_accounts // 25), max(2, n_accounts // 100)
    merchants = ids[:n_merchants]
    employers = ids[n_merchants:n_merchants + n_employers]
    people = ids[n_merchants + n_employers:]
    # Disjoint roles: fraud actors never overlap with each other.
    pool = list(rng.permutation(people))
    rows, truth = [], {}

    def take(n):
        if len(pool) < n:
            raise ValueError("n_accounts is too small for the injected scenarios")
        return [pool.pop() for _ in range(n)]

    def add(ts, sender, receiver, amount, channel=None):
        rows.append((ts, sender, receiver, round(float(amount), 2),
                     channel or str(rng.choice(CHANNELS, p=[0.6, 0.2, 0.15, 0.05]))))

    def when(lo=0, hi=days - 1):
        return start + timedelta(days=int(rng.integers(lo, hi + 1)),
                                 hours=int(rng.integers(8, 22)),
                                 minutes=int(rng.integers(0, 60)))

    # Everyday traffic.
    people_array, merchant_array = np.array(people), np.array(merchants)
    for _ in range(n_background):
        sender = str(rng.choice(people_array))
        if rng.random() < 0.55:
            receiver = str(rng.choice(merchant_array))
        else:
            receiver = str(rng.choice(people_array))
        if sender != receiver:
            add(when(), sender, receiver, min(rng.lognormal(7.2, 1.0), 40000))

    # Lookalike 1: monthly payroll, a large burst that is legitimate.
    for employer in employers:
        staff = [str(x) for x in rng.choice(people, size=min(25, len(people)), replace=False)]
        salary = {s: rng.uniform(25000, 70000) for s in staff}
        for month in range(3):
            pay_time = start + timedelta(days=5 + 30 * month, hours=10)
            for i, s in enumerate(staff):
                add(pay_time + timedelta(seconds=20 * i), employer, s, salary[s], "NEFT")

    # Lookalike 2: merchant settlements to suppliers.
    for merchant in merchants:
        supplier = str(rng.choice([m for m in merchants if m != merchant]))
        for week in range(days // 7):
            add(start + timedelta(days=7 * week + 2, hours=23), merchant, supplier,
                rng.uniform(15000, 40000), "NEFT")

    recent = days - 25  # keep part of the fraud inside the held-out window

    def mule_chain(day_lo, day_hi, hops, loop):
        victim, *mules = take(hops + 1)
        t = when(day_lo, day_hi)
        amount = float(rng.uniform(180000, 450000))
        path = [victim] + mules
        add(t, path[0], path[1], amount, "IMPS")
        for a, b in zip(path[1:], path[2:]):
            t += timedelta(minutes=int(rng.integers(2, 9)))
            amount *= float(rng.uniform(0.95, 0.99))
            add(t, a, b, amount, "IMPS")
        t += timedelta(minutes=int(rng.integers(2, 9)))
        if loop:
            add(t, mules[-1], mules[0], amount * 0.97, "IMPS")
        else:
            # Part leaves the institution, part is still parked in the last mule.
            add(t, mules[-1], f"EXT-{rng.integers(1000, 9999)}", amount * 0.6, "IMPS")
        for m in mules:
            truth[m] = "Mule chain"

    for i in range(6):
        lo, hi = (recent, days - 2) if i % 2 else (10, recent)
        mule_chain(lo, hi, hops=int(rng.integers(3, 6)), loop=i % 3 == 0)

    # Round-tripping rings.
    for i in range(4):
        ring = take(int(rng.integers(3, 5)))
        lo, hi = (recent, days - 2) if i % 2 else (10, recent)
        t, amount = when(lo, hi), float(rng.uniform(100000, 300000))
        for j, a in enumerate(ring):
            add(t, a, ring[(j + 1) % len(ring)], amount, "NEFT")
            t += timedelta(hours=int(rng.integers(1, 4)))
            amount *= 0.98
        truth.update({a: "Circular flow" for a in ring})

    # Structuring: several senders stay just under the review threshold.
    for i in range(3):
        collector, *feeders = take(5)
        lo, hi = (recent, days - 3) if i % 2 == 0 else (10, recent)
        t = when(lo, hi)
        for f in feeders:
            for _ in range(2):
                t += timedelta(hours=int(rng.integers(1, 6)))
                add(t, f, collector, rng.uniform(46000, 49900), "UPI")
        # The collector then sweeps the pooled money out of the institution.
        add(t + timedelta(hours=2), collector, f"EXT-{rng.integers(1000, 9999)}",
            rng.uniform(340000, 370000), "RTGS")
        truth.update({a: "Structuring" for a in [collector, *feeders]})

    # Dormant accounts that suddenly move money.
    dormant = take(4)
    rows = [r for r in rows if r[1] not in dormant and r[2] not in dormant]
    for i, account in enumerate(dormant):
        lo, hi = (recent, days - 2) if i % 2 else (60, recent)
        t = when(lo, hi)
        source = take(1)[0]
        add(t, source, account, rng.uniform(250000, 500000), "RTGS")
        for k in range(4):
            add(t + timedelta(minutes=12 * (k + 1)), account, f"EXT-{rng.integers(1000, 9999)}",
                rng.uniform(45000, 60000), "IMPS")
        truth[account] = "Dormant activation"

    tx = pd.DataFrame(rows, columns=["timestamp", "sender", "receiver", "amount", "channel"])
    tx = tx[tx["timestamp"] <= END_DATE].sort_values("timestamp", kind="stable").reset_index(drop=True)
    tx.insert(0, "txn_id", [f"TXN{i:07d}" for i in range(1, len(tx) + 1)])

    segment = {**{m: "merchant" for m in merchants}, **{e: "employer" for e in employers}}
    accounts = pd.DataFrame({
        "account_id": ids,
        "holder": [fake.company() if i in segment else fake.name() for i in ids],
        "segment": [segment.get(i, "individual") for i in ids],
    })
    # Declared monthly turnover, as captured at onboarding (KYC).
    typical = {"merchant": 3_000_000, "employer": 2_500_000, "individual": 120_000}
    accounts["declared_monthly"] = [
        round(typical[s] * float(rng.uniform(0.8, 1.6)), -3) for s in accounts["segment"]
    ]
    return accounts, tx, truth
