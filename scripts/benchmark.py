"""Time the scoring engine on growing synthetic data: python -m scripts.benchmark"""
import time

from utils.data_generator import generate_sample_data
from utils.fraud_detector import FraudDetector

for n_accounts, n_transfers in [(300, 5_000), (3_000, 50_000), (12_000, 200_000)]:
    accounts, tx, _ = generate_sample_data(n_accounts=n_accounts, n_background=n_transfers)
    started = time.perf_counter()
    FraudDetector(tx, accounts).detect_fraud()
    print(f"{len(tx):>8,} transfers  {n_accounts:>6,} accounts  {time.perf_counter() - started:6.1f} s", flush=True)
