import io

import pandas as pd
import pytest

from utils.case_manager import AuditLog, build_cases
from utils.data_generator import generate_sample_data
from utils.fraud_detector import FraudDetector
from utils.graph_analyzer import find_cycles, trace_funds
from utils.loader import derive_accounts, load_transactions


def transfers(*rows):
    return pd.DataFrame(
        [(f"T{i}", pd.Timestamp("2026-01-01") + pd.Timedelta(minutes=m), s, r, a, "UPI")
         for i, (m, s, r, a) in enumerate(rows)],
        columns=["txn_id", "timestamp", "sender", "receiver", "amount", "channel"])


@pytest.fixture(scope="module")
def demo():
    accounts, tx, truth = generate_sample_data()
    detector = FraudDetector(tx, accounts)
    return accounts, tx, truth, detector, detector.detect_fraud()


def test_time_ordered_loop_is_found():
    tx = transfers((0, "A", "B", 50000), (3, "B", "C", 49000), (8, "C", "A", 48000))
    assert [c["txn_ids"] for c in find_cycles(tx)] == [["T0", "T1", "T2"]]


def test_loop_that_goes_back_in_time_is_ignored():
    tx = transfers((20, "A", "B", 50000), (10, "B", "C", 49000), (0, "C", "A", 48000))
    assert find_cycles(tx) == []


def test_trace_conserves_money_and_marks_blind_spots():
    tx = transfers((0, "V", "M1", 100000), (5, "M1", "M2", 90000), (9, "M2", "EXT-1", 40000),
                   (10, "M2", "M3", 500000))
    _, holdings, external = trace_funds(tx, "T0")
    assert holdings == {"M1": 10000, "M3": 50000}
    assert external == {"EXT-1": 40000}


def test_flags_are_injected_cases_and_payroll_is_not_flagged(demo):
    _, _, truth, detector, scores = demo
    flagged = set(scores[scores["risk_level"] != "LOW"]["account_id"])
    assert flagged and flagged <= set(truth)
    assert detector.suppressed
    assert not flagged & set(detector.suppressed)


def test_every_typology_is_caught(demo):
    _, _, truth, _, scores = demo
    flagged = set(scores[scores["risk_level"] != "LOW"]["account_id"])
    assert {truth[a] for a in flagged} == set(truth.values())


def test_every_signal_has_evidence(demo):
    scores = demo[4]
    for row in scores.itertuples():
        assert set(row.patterns) == set(row.evidence)
        assert all(row.evidence.values())


def test_cases_have_stable_ids(demo):
    _, tx, _, _, scores = demo
    first = [c["case_id"] for c in build_cases(tx, scores)]
    assert first == [c["case_id"] for c in build_cases(tx, scores)]
    assert len(first) == len(set(first))


def test_audit_log_detects_tampering(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    with pytest.raises(ValueError):
        log.record("CASE-1", "Dismiss", "  ", "a")
    log.record("CASE-1", "Escalate", "", "a")
    log.record("CASE-2", "Dismiss", "payroll", "a")
    assert log.verify()
    log.path.write_text(log.path.read_text().replace("Escalate", "Dismiss"))
    assert not log.verify()


def test_loader_validates_and_derives_accounts():
    good = "txn_id,timestamp,sender,receiver,amount,channel\n1,2026-01-01 10:00,A,EXT-9,100,UPI\n"
    tx, truth = load_transactions(io.StringIO(good))
    assert not truth and list(derive_accounts(tx)["account_id"]) == ["A"]
    FraudDetector(tx, derive_accounts(tx)).detect_fraud()
    with pytest.raises(ValueError):
        load_transactions(io.StringIO("a,b\n1,2\n"))
    with pytest.raises(ValueError):
        load_transactions(io.StringIO(good.replace(",100,", ",-5,")))
