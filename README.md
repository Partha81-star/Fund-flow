# Fund Flow Intelligence

**Find the mule network behind a transfer, not just the odd transfer.**

An investigation workbench for money-mule and layered transaction networks, built for TechFiesta 2027, problem statement **FT-04** (team Neural_Mavericks). Accounts and transfers go in; ranked, explained cases come out.

**Live demo:** https://fundflow-ft04.vercel.app (synthetic data; decisions stay in your browser; CSV upload works when run locally)

## Run it

```bash
pip install -r requirements.txt
python -m server
```

It opens in your browser (http://localhost:8420, or the next free port). The built frontend is included, so Node is not needed to run it.

To change the UI: `cd frontend && npm install && npm run dev` (with `python -m server` running), then `npm run build`.

Tests: `pip install pytest httpx && python -m pytest`

## What it does

| FT-04 capability | How | Where |
|---|---|---|
| Transaction graph | Directed multigraph with time and amount on every edge | Network explorer |
| Community detection | Louvain on amount-weighted links | Network explorer |
| Suspicious accounts | Seven weighted signals; Isolation Forest breaks ties | Overview |
| Circular transactions | Time-ordered cycle search, bounded length and window | Case file |
| Multi-hop analysis | Time-respecting money trail from any transfer | Case file |
| Risk propagation | Personalised PageRank from high-risk accounts | Network explorer |
| Investigation | Replay, evidence rows, decision, draft report | Case file |

## What makes it different

- **Recovery plan.** Follows a disputed payment forward and says how much to hold in each account, so genuine balances stay usable. Money that left the institution is shown as a blind spot.
- **Evidence first.** Every score opens to the signals and the exact transfer IDs that produced it.
- **Lookalike testing.** Payroll and merchant payouts are in the test data, and recurring payroll is not flagged for velocity.
- **Tamper-evident decisions.** Escalate, dismiss or request context goes into a hash-chained log. Dismissing needs a reason.
- **Privacy.** Runs locally with no external AI or cloud calls; account IDs can be masked on screen and in exports.

## Scoring

Triggered weights are added and capped at 1. HIGH is 0.70 or more, MEDIUM 0.40 to 0.69.

| Signal | Weight | Fires when |
|---|---|---|
| Rapid layering | 0.30 | 50-110% of a large credit leaves within 30 minutes |
| Circular flow | 0.35 | Money returns to its source in time order within 24 hours |
| Structuring | 0.25 | Three or more transfers just under the threshold within 72 hours |
| Dormant activation | 0.40 | A burst of value after 45 idle days |
| Profile mismatch | 0.30 | 30-day outflow above 4x declared turnover |
| High velocity | 0.30 | 8 or more transfers in an hour, excluding recurring payroll |
| Amount anomaly | 0.30 | A rare amount far outside the account's usual range |

## Your own data

Upload a CSV with `txn_id, timestamp, sender, receiver, amount, channel` (up to 200,000 rows), or an IBM AMLworld transaction file. Prefix accounts held at other institutions with `EXT-`. Profile mismatch needs declared turnover, so it is skipped for uploads.

## Performance

Scoring time measured with `python -m scripts.benchmark` on one laptop, single process:

| Transfers | Accounts | Time |
|---|---|---|
| 5,345 | 300 | 1.3 s |
| 53,645 | 3,000 | 8 s |
| 214,723 | 12,000 | 32 s |

Pilot path beyond this: score dated windows in batches, update incrementally, and move the graph to a graph database.

## Limitations

- Demo data is synthetic and contains the patterns the signals look for. The evaluation page is a simulation, not evidence of real-world accuracy.
- We have not yet benchmarked on AMLworld.
- The engine sees only the data supplied. A flag is a lead for a human to review, not proof of fraud.
- There is no login or role-based access yet. The analyst name is self-declared, and the audit log detects edits but cannot stop someone replacing the whole file.

## Layout

```
frontend/               React interface (Vite, Cytoscape.js)
server/api.py           FastAPI, also serves the built frontend
utils/fraud_detector.py Seven signals and scoring
utils/graph_analyzer.py Cycles, money trails, communities, PageRank
utils/case_manager.py   Cases, hold plan, reports, audit log
utils/evaluation.py     Baseline comparison on a held-out period
utils/data_generator.py Seeded synthetic data
utils/loader.py         CSV and AMLworld import
tests/                  Engine and page smoke tests
```

## Open-source components

FastAPI, Uvicorn, React, React Router, Vite, Cytoscape.js, NetworkX, scikit-learn, pandas, NumPy, SciPy, Faker.
