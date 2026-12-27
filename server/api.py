"""HTTP API over the detection engine. It also serves the built React app."""
import io
import os
import threading
import uuid
from functools import lru_cache
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from utils.case_manager import AuditLog, build_cases, draft_report, hold_plan, likely_source_transfer
from utils.chatbot import FraudDetectionChatbot
from utils.data_generator import generate_sample_data
from utils.evaluation import evaluate
from utils.fraud_detector import WEIGHTS, Config, FraudDetector
from utils.graph_analyzer import communities, propagate_risk
from utils.loader import derive_accounts, load_transactions

MAX_UPLOAD = 50 * 1024 * 1024
MAX_UPLOADS_KEPT = 3
# Public demo (Vercel): many short-lived instances and no login, so nothing is stored on the server.
PUBLIC = bool(os.environ.get("VERCEL") or os.environ.get("PUBLIC_DEMO"))
DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"

app = FastAPI(title="Fund Flow Intelligence API")
# Local tool: refuse other host names, which blocks DNS-rebinding from a web page.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
                   + (["*.vercel.app"] if PUBLIC else []))
audit = AuditLog()
audit_lock = threading.Lock()
uploads = {}


@lru_cache(maxsize=1)
def demo():
    accounts, tx, truth = generate_sample_data()
    return {"name": "Synthetic demo data", "accounts": accounts, "tx": tx, "truth": truth}


def dataset(ds):
    if ds == "demo":
        return demo()
    if ds not in uploads:
        raise HTTPException(404, "That upload is no longer loaded. Upload the file again.")
    return uploads[ds]


@lru_cache(maxsize=8)
def analyse(ds, threshold):
    data = dataset(ds)
    threshold = min(max(threshold, 10_000), 1_000_000)
    detector = FraudDetector(data["tx"], data["accounts"], Config(review_threshold=threshold))
    scores = detector.detect_fraud()
    return scores, build_cases(data["tx"], scores), detector.suppressed


def masker(mask):
    def apply(account):
        if not mask or account.startswith("EXT-"):
            return account
        return account[:3] + "•••" + account[-3:]
    return apply


def rows(frame, mask):
    """Transfers as JSON, with account IDs masked before they leave the server."""
    hide = masker(mask)
    return [{"txn_id": r["txn_id"], "time": r["timestamp"].isoformat(), "sender": hide(r["sender"]),
             "receiver": hide(r["receiver"]), "amount": float(r["amount"]), "channel": r["channel"],
             **({"traced": float(r["traced"]), "hop": int(r["hop"])} if "hop" in r else {})}
            for r in frame.to_dict("records")]


def graph(edges, levels, mask):
    hide = masker(mask)
    nodes = sorted(set(edges["sender"]) | set(edges["receiver"]))
    return {
        "nodes": [{"id": hide(n), "level": "EXTERNAL" if n.startswith("EXT-") else levels.get(n, "LOW")}
                  for n in nodes],
        "edges": [{"id": r["txn_id"], "source": hide(r["sender"]), "target": hide(r["receiver"]),
                   "amount": float(r["amount"])} for r in edges.to_dict("records")],
    }


def find_case(ds, threshold, case_id):
    for case in analyse(ds, threshold)[1]:
        if case["case_id"] == case_id:
            return case
    raise HTTPException(404, "Case not found.")


def levels_of(scores):
    return dict(zip(scores["account_id"], scores["risk_level"]))


def summary(case):
    return {"case_id": case["case_id"], "rank": case["rank"], "level": case["level"],
            "score": case["score"], "accounts": len(case["accounts"]), "value": case["value"],
            "signals": case["signals"]}


@app.get("/api/config")
def config():
    return {"public": PUBLIC}


@app.get("/api/overview")
def overview(ds: str = "demo", threshold: int = 50_000):
    data = dataset(ds)
    scores, cases, suppressed = analyse(ds, threshold)
    counts = scores["patterns"].explode().value_counts()
    return {
        "source": data["name"], "transfers": len(data["tx"]), "accounts": len(data["accounts"]),
        "high": int((scores["risk_level"] == "HIGH").sum()), "cases": [summary(c) for c in cases],
        "value": sum(c["value"] for c in cases), "suppressed": len(suppressed),
        "signals": [{"name": n, "count": int(v)} for n, v in counts.items()],
    }


@app.get("/api/cases/{case_id}")
def case_detail(case_id: str, ds: str = "demo", threshold: int = 50_000, mask: bool = False):
    case = find_case(ds, threshold, case_id)
    tx, scores = dataset(ds)["tx"], analyse(ds, threshold)[0].set_index("account_id")
    accounts = []
    for account in case["accounts"]:
        row = scores.loc[account]
        accounts.append({
            "id": masker(mask)(account), "score": float(row["fraud_score"]), "level": row["risk_level"],
            "signals": [{"name": name, "weight": WEIGHTS[name], "transfers": rows(tx[tx["txn_id"].isin(ids)], mask)}
                        for name, ids in row["evidence"].items()],
        })
    history = [e for e in audit.entries() if e["case_id"] == case_id]
    return {**summary(case), "accounts": accounts, "transfers": rows(case["transfers"], mask),
            "graph": graph(case["transfers"], scores["risk_level"].to_dict(), mask),
            "source": likely_source_transfer(case), "decision": history[-1] if history else None}


@app.get("/api/cases/{case_id}/hold")
def hold(case_id: str, txn: str, ds: str = "demo", threshold: int = 50_000, mask: bool = False):
    case = find_case(ds, threshold, case_id)
    lookup = case["transfers"].set_index("txn_id")
    if txn not in lookup.index:
        raise HTTPException(404, "That transfer is not part of this case.")
    trail, plan, external = hold_plan(dataset(ds)["tx"], txn)
    levels, hide = levels_of(analyse(ds, threshold)[0]), masker(mask)
    return {
        "amount": float(lookup.at[txn, "amount"]),
        "held": float(sum(p["hold_amount"] for p in plan)),
        "left": float(sum(external.values())),
        "plan": [{"account": hide(p["account_id"]), "hold": float(p["hold_amount"]),
                  "level": levels.get(p["account_id"], "LOW")} for p in plan],
        "external": [{"account": a, "amount": float(v)} for a, v in external.items()],
        "trail": rows(trail, mask),
    }


@app.get("/api/cases/{case_id}/report")
def report(case_id: str, ds: str = "demo", threshold: int = 50_000, mask: bool = False):
    case = find_case(ds, threshold, case_id)
    history = [e for e in audit.entries() if e["case_id"] == case_id]
    return draft_report(case, history[-1] if history else None, masker(mask))


class Decision(BaseModel):
    decision: str
    reason: str = Field("", max_length=1000)
    analyst: str = Field("analyst", max_length=80)
    previous: str = Field("0" * 64, max_length=64)  # public demo: last hash in the browser's log


class Trail(BaseModel):
    entries: list[dict] = Field(max_length=500)


@app.post("/api/cases/{case_id}/decision")
def decide(case_id: str, body: Decision, ds: str = "demo", threshold: int = 50_000):
    find_case(ds, threshold, case_id)
    try:
        if PUBLIC:
            return audit.make_entry(case_id, body.decision, body.reason, body.analyst, body.previous)
        with audit_lock:
            return audit.record(case_id, body.decision, body.reason, body.analyst)
    except ValueError as error:
        raise HTTPException(422, str(error))


@app.get("/api/network")
def network(view: str = "flagged", minimum: float = 25_000, community: int = 0,
            ds: str = "demo", threshold: int = 50_000, mask: bool = False):
    tx, scores = dataset(ds)["tx"], analyse(ds, threshold)[0]
    levels, hide = levels_of(scores), masker(mask)
    large = tx[tx["amount"] >= minimum]
    flagged = set(scores[scores["risk_level"] != "LOW"]["account_id"])
    result = {"nodes": [], "edges": [], "communities": [], "exposure": [], "total": 0}
    if view == "exposure":
        seeds = set(scores[scores["risk_level"] == "HIGH"]["account_id"])
        ranked = sorted(propagate_risk(tx, seeds).items(), key=lambda item: -item[1])[:20]
        result["exposure"] = [{"account": hide(a), "exposure": v, "level": levels.get(a, "EXTERNAL")}
                              for a, v in ranked]
        return result
    if view == "communities":
        groups = [g for g in communities(large) if g & flagged] if len(large) else []
        groups.sort(key=lambda g: (-len(g & flagged), len(g), min(g)))
        result["communities"] = [{"accounts": len(g), "flagged": len(g & flagged)} for g in groups]
        if not groups:
            return result
        chosen = groups[min(max(community, 0), len(groups) - 1)]
        edges = large[large["sender"].isin(chosen) & large["receiver"].isin(chosen)]
    else:
        edges = large[large["sender"].isin(flagged) | large["receiver"].isin(flagged)]
    total = len(edges)
    return {**result, **graph(edges.nlargest(400, "amount"), levels, mask), "total": total}


@app.get("/api/evaluation")
def evaluation(days: int = 30, budget: int = 20, ds: str = "demo"):
    data = dataset(ds)
    if not data["truth"]:
        return {"rows": [], "positives": 0, "reason": "This file has no fraud labels, so there is nothing to measure against."}
    result = evaluate(data["tx"], data["accounts"], data["truth"], min(max(days, 7), 60), min(max(budget, 5), 100))
    if result is None:
        return {"rows": [], "positives": 0, "reason": "The held-out period has no labelled cases."}
    table, positives = result
    return {"rows": table.to_dict("records"), "positives": positives, "reason": ""}


class Question(BaseModel):
    question: str = Field(max_length=500)


@app.post("/api/chat")
def chat(body: Question, ds: str = "demo", threshold: int = 50_000, mask: bool = False):
    scores, cases, _ = analyse(ds, threshold)
    context = {"scores": scores, "cases": cases, "mask": masker(mask)}
    return {"answer": FraudDetectionChatbot().get_response(body.question, context)}


@app.get("/api/audit")
def audit_trail():
    return {"valid": audit.verify(), "entries": audit.entries() if audit.verify() else []}


@app.post("/api/audit/verify")
def verify_trail(body: Trail):
    return {"valid": audit.verify_chain(body.entries)}


@app.post("/api/upload")
def upload(file: UploadFile):
    if PUBLIC:
        raise HTTPException(403, "Upload is switched off on the public demo. Run the app locally to use your own file.")
    content = file.file.read(MAX_UPLOAD + 1)
    if len(content) > MAX_UPLOAD:
        raise HTTPException(413, "The file is larger than 50 MB.")
    try:
        tx, truth = load_transactions(io.BytesIO(content))
    except (ValueError, pd.errors.ParserError, UnicodeDecodeError) as error:
        raise HTTPException(422, f"Could not read the file. {error}")
    ds = uuid.uuid4().hex
    while len(uploads) >= MAX_UPLOADS_KEPT:
        uploads.pop(next(iter(uploads)))
    uploads[ds] = {"name": Path(file.filename or "upload.csv").name, "tx": tx,
                   "accounts": derive_accounts(tx), "truth": truth}
    return {"ds": ds}


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Unknown API route.")
        return FileResponse(DIST / "index.html")
