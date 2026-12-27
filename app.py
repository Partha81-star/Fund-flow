"""Fund Flow Intelligence: investigation workbench for money-mule and layering networks."""
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.case_manager import DECISIONS, AuditLog, build_cases, draft_report, hold_plan, likely_source_transfer
from utils.chatbot import HELP, FraudDetectionChatbot
from utils.data_generator import generate_sample_data
from utils.evaluation import evaluate
from utils.fraud_detector import WEIGHTS, Config, FraudDetector
from utils.graph_analyzer import COLORS, communities, network_figure, propagate_risk
from utils.loader import derive_accounts, load_transactions

st.set_page_config(page_title="Fund Flow Intelligence", page_icon="🔗", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2.5rem; max-width: 1300px;}
[data-testid="stMetric"] {background:#fff; border:1px solid #e2e8f0; border-radius:12px; padding:14px 18px;}
[data-testid="stSidebar"] {background:#0f172a;}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 {color:#e2e8f0;}
[data-testid="stSidebar"] button p, [data-testid="stSidebar"] [data-testid="stFileUploader"] span {color:#0f172a;}
.badge {display:inline-block; padding:3px 12px; border-radius:999px; color:#fff; font-size:.8rem; font-weight:600;}
</style>
""", unsafe_allow_html=True)

audit = AuditLog()
LOGO = """<svg xmlns="http://www.w3.org/2000/svg" width="200" height="40">
<circle cx="8" cy="30" r="6" fill="#3b82f6"/><circle cx="20" cy="10" r="6" fill="#f59e0b"/>
<circle cx="32" cy="28" r="6" fill="#ef4444"/><path d="M8 30L20 10L32 28" stroke="#94a3b8" stroke-width="2" fill="none"/>
<text x="48" y="28" font-family="sans-serif" font-size="22" font-weight="700" fill="#f8fafc">Fund Flow</text></svg>"""


def inr(value):
    """Indian digit grouping: ₹12,34,567."""
    digits = str(int(round(value)))
    head, tail = digits[:-3], digits[-3:]
    while len(head) > 2:
        tail, head = head[-2:] + "," + tail, head[:-2]
    return "₹" + (head + "," if head else "") + tail


def mask(account):
    if not st.session_state.get("mask_ids") or account.startswith("EXT-"):
        return account
    return account[:3] + "•••" + account[-3:]


def badge(level):
    return f'<span class="badge" style="background:{COLORS[level]}">{level}</span>'


def mask_frame(frame, columns=("sender", "receiver")):
    frame = frame.copy()
    for column in columns:
        frame[column] = frame[column].map(mask)
    return frame


@st.cache_data(show_spinner="Analysing transfers…")
def analyse(accounts, tx, config):
    detector = FraudDetector(tx, accounts, Config(**config))
    scores = detector.detect_fraud()
    return scores, build_cases(tx, scores), detector.suppressed


@st.cache_data(show_spinner="Generating synthetic data…")
def sample():
    return generate_sample_data()


@st.cache_data(show_spinner="Running held-out evaluation…")
def run_evaluation(tx, accounts, truth, days, budget):
    return evaluate(tx, accounts, truth, days, budget)


@st.cache_data(show_spinner="Drawing network…", max_entries=64)
def figure(edges, risk, labels, height):
    return network_figure(edges, risk, labels, height)


@st.fragment
def replay(case, levels, names):
    """A fragment, so moving the slider redraws only this graph."""
    transfers = case["transfers"]
    step = len(transfers)
    if step > 1:
        step = st.slider("Step through the transfers in time order", 1, len(transfers), len(transfers),
                         key=f"step_{case['case_id']}")
    shown = transfers.iloc[:step]
    st.plotly_chart(figure(shown, levels, names, 480), width="stretch")
    last = shown.iloc[-1]
    st.caption(f"{last.timestamp:%d %b %H:%M} · {mask(last.sender)} → {mask(last.receiver)} · "
               f"{inr(last.amount)} · ✕ marks accounts outside this data")


def sidebar():
    st.sidebar.caption("Money-mule & layering network intelligence")
    upload = st.sidebar.file_uploader("Analyse your own transfers (CSV)", type="csv",
                                      help="Columns: txn_id, timestamp, sender, receiver, amount, channel. "
                                           "IBM AMLworld files also work. Prefix unknown banks' accounts with EXT-.")
    if upload is not None:
        try:
            tx, truth = load_transactions(upload)
            accounts, source = derive_accounts(tx), upload.name
        except (ValueError, pd.errors.ParserError, UnicodeDecodeError) as error:
            st.sidebar.error(f"Could not read the file. {error}")
            upload = None
    if upload is None:
        accounts, tx, truth = sample()
        source = "Synthetic demo data"
    threshold = st.sidebar.number_input("Structuring threshold (₹)", 10_000, 10_00_000,
                                        int(Config.review_threshold), step=5_000)
    st.sidebar.toggle("Mask account IDs", key="mask_ids")
    st.sidebar.text_input("Analyst name", value="analyst", key="analyst")
    st.sidebar.caption(f"Source: {source}\n\n{len(tx):,} transfers · {len(accounts):,} accounts")
    scores, cases, suppressed = analyse(accounts, tx, Config(review_threshold=threshold).as_dict())
    return {"accounts": accounts, "tx": tx, "truth": truth, "scores": scores,
            "cases": cases, "suppressed": suppressed, "mask": mask}


def overview():
    data = st.session_state.data
    tx, scores, cases = data["tx"], data["scores"], data["cases"]
    st.title("Network risk overview")
    st.caption("Find the mule network behind a transfer, not just the odd transfer.")
    a, b, c, d = st.columns(4)
    a.metric("Transfers analysed", f"{len(tx):,}")
    b.metric("High-risk accounts", int((scores["risk_level"] == "HIGH").sum()))
    c.metric("Open cases", len(cases))
    d.metric("Value in case evidence", inr(sum(x["value"] for x in cases)))

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Review queue")
        if not cases:
            st.success("No account reached the review threshold.")
        else:
            st.dataframe(pd.DataFrame([{
                "Rank": x["rank"], "Case": x["case_id"], "Level": x["level"], "Score": x["score"],
                "Accounts": len(x["accounts"]), "Evidence value": inr(x["value"]),
                "Signals": ", ".join(x["signals"])} for x in cases]), hide_index=True, width="stretch")
    with right:
        st.subheader("Signals firing")
        counts = scores["patterns"].explode().value_counts()
        if len(counts):
            fig = px.bar(x=counts.values, y=counts.index, orientation="h", labels={"x": "Accounts", "y": ""})
            fig.update_layout(height=330, margin=dict(l=0, r=0, t=0, b=0))
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig, width="stretch")
    if data["suppressed"]:
        st.info(f"{len(data['suppressed'])} payroll-like burst(s) were recognised as legitimate "
                "and not flagged for velocity.")


def case_file():
    data = st.session_state.data
    st.title("Case file")
    cases = data["cases"]
    if not cases:
        st.info("There are no cases to investigate.")
        return
    by_id = {c["case_id"]: c for c in cases}
    chosen = st.selectbox("Case", list(by_id), format_func=lambda i: (
        f"#{by_id[i]['rank']} · {i} · {by_id[i]['level']} {by_id[i]['score']:.2f} · "
        f"{len(by_id[i]['accounts'])} account(s)"))
    case = by_id[chosen]
    transfers = case["transfers"]
    st.markdown(f"{badge(case['level'])} &nbsp; **{', '.join(case['signals'])}**", unsafe_allow_html=True)

    trail_tab, hold_tab, evidence_tab, decide_tab = st.tabs(
        ["Replay the money", "Recovery plan", "Evidence", "Decision & report"])
    levels = dict(zip(data["scores"]["account_id"], data["scores"]["risk_level"]))
    names = {a: mask(a) for a in set(data["tx"]["sender"]) | set(data["tx"]["receiver"])}

    with trail_tab:
        replay(case, levels, names)

    with hold_tab:
        st.write("Pick the victim's payment. The engine follows that money forward for 24 hours and "
                 "shows **how much to hold in each account**, so genuine balances stay usable.")
        options = transfers["txn_id"].tolist()
        lookup = transfers.set_index("txn_id")
        source = st.selectbox("Disputed transfer", options, index=options.index(likely_source_transfer(case)),
                              format_func=lambda t: f"{t} · {mask(lookup.at[t, 'sender'])} → "
                                                    f"{mask(lookup.at[t, 'receiver'])} · {inr(lookup.at[t, 'amount'])}",
                              key=f"source_{chosen}")
        trail, plan, external = hold_plan(data["tx"], source)
        amount = float(lookup.at[source, "amount"])
        held, lost = sum(p["hold_amount"] for p in plan), sum(external.values())
        a, b, c = st.columns(3)
        a.metric("Disputed amount", inr(amount))
        b.metric(f"Still traceable here ({held / amount:.0%})", inr(held))
        c.metric("Left this institution", inr(lost))
        if plan:
            st.dataframe(pd.DataFrame([{"Account": mask(p["account_id"]), "Hold only": inr(p["hold_amount"]),
                                        "Account risk": levels.get(p["account_id"], "LOW")}
                                       for p in plan]), hide_index=True, width="stretch")
        for account, value in external.items():
            st.warning(f"Blind spot: {inr(value)} went to {account}. Request context from that institution.")
        with st.expander(f"Traced trail ({len(trail)} hops)"):
            st.dataframe(mask_frame(trail)[["hop", "timestamp", "sender", "receiver", "amount", "traced"]],
                         hide_index=True, width="stretch")
        st.caption("Assumes received money is spent first. A hold is a recommendation for an authorised officer.")

    with evidence_tab:
        rows = data["scores"].set_index("account_id")
        for account in case["accounts"]:
            row = rows.loc[account]
            with st.expander(f"{mask(account)} · {row['fraud_score']:.2f} {row['risk_level']}"):
                for signal, ids in row["evidence"].items():
                    st.markdown(f"**{signal}** (+{WEIGHTS[signal]:.2f})")
                    st.dataframe(mask_frame(data["tx"][data["tx"]["txn_id"].isin(ids)]),
                                 hide_index=True, width="stretch")

    with decide_tab:
        history = [e for e in audit.entries() if e["case_id"] == chosen]
        if history:
            st.info(f"Latest decision: **{history[-1]['decision']}** by {history[-1]['analyst']}")
        with st.form(f"decision_{chosen}", clear_on_submit=True):
            decision = st.radio("Decision", DECISIONS, horizontal=True)
            reason = st.text_area("Reason (required to dismiss)")
            if st.form_submit_button("Record decision", type="primary"):
                try:
                    audit.record(chosen, decision, reason, st.session_state.analyst)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
        report = draft_report(case, history[-1] if history else None, mask)
        st.download_button("Download draft case report (JSON)", json.dumps(report, indent=2),
                           file_name=f"{chosen}.json", mime="application/json")


def network():
    data = st.session_state.data
    st.title("Network explorer")
    tx, scores = data["tx"], data["scores"]
    levels = dict(zip(scores["account_id"], scores["risk_level"]))
    left, right = st.columns([1, 3])
    with left:
        view = st.radio("View", ["Flagged neighbourhood", "Communities", "Risk exposure"])
        minimum = st.slider("Minimum transfer (₹)", 0, 2_00_000, 25_000, step=5_000)
    large = tx[tx["amount"] >= minimum]
    flagged = set(scores[scores["risk_level"] != "LOW"]["account_id"])
    with right:
        if view == "Flagged neighbourhood":
            edges = large[large["sender"].isin(flagged) | large["receiver"].isin(flagged)]
        elif view == "Communities":
            groups = [g for g in communities(large) if g & flagged] if len(large) else []
            if not groups:
                st.info("No community contains a flagged account.")
                return
            groups.sort(key=lambda g: (-len(g & flagged), len(g)))
            index = st.selectbox("Louvain community", range(len(groups)), format_func=lambda i: (
                f"Community {i + 1}: {len(groups[i])} accounts, {len(groups[i] & flagged)} flagged"))
            edges = large[large["sender"].isin(groups[index]) & large["receiver"].isin(groups[index])]
        else:
            seeds = set(scores[scores["risk_level"] == "HIGH"]["account_id"])
            exposure = propagate_risk(tx, seeds)
            st.write("Accounts not rated HIGH that sit closest downstream of HIGH-risk money "
                     "(personalised PageRank). Exposure is a lead, not a score against them.")
            st.dataframe(pd.DataFrame([{"Account": mask(a), "Exposure": v, "Own level": levels.get(a, "EXTERNAL")}
                                       for a, v in sorted(exposure.items(), key=lambda x: -x[1])[:20]]),
                         hide_index=True, width="stretch")
            return
        if len(edges) > 400:
            st.caption(f"Showing the 400 largest of {len(edges):,} transfers.")
            edges = edges.nlargest(400, "amount")
        names = {a: mask(a) for a in set(edges["sender"]) | set(edges["receiver"])}
        st.plotly_chart(figure(edges, levels, names, 620), width="stretch")


def evaluation():
    data = st.session_state.data
    st.title("Does the graph approach help?")
    st.write("Three ways of choosing which accounts an analyst reviews, on the same review budget, "
             "measured on a later held-out period.")
    if not data["truth"]:
        st.info("This file has no fraud labels, so there is nothing to measure against.")
        return
    a, b = st.columns(2)
    days = a.slider("Held-out period (days)", 14, 45, 30)
    budget = b.slider("Review budget (accounts)", 10, 60, 20)
    result = run_evaluation(data["tx"], data["accounts"], data["truth"], days, budget)
    if result is None:
        st.info("The held-out period has no labelled cases.")
        return
    table, positives = result
    fig = px.bar(table, x="Approach", y=["True cases found", "False escalations"], barmode="group")
    fig.update_layout(legend_title="", yaxis_title="Accounts")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(table.style.format({"Precision": "{:.0%}", "Recall": "{:.0%}"}), hide_index=True, width="stretch")
    st.warning(f"{positives} labelled accounts were active in the period. On synthetic data this is a "
               "simulation: we injected the patterns the signals look for, so it is not evidence of "
               "real-world accuracy.")


def assistant():
    st.title("Case assistant")
    st.caption("Rule-based answers from the loaded data. Nothing is sent to an external service. " + HELP)
    history = st.session_state.setdefault("chat", [])
    for message in history:
        st.chat_message(message["role"]).markdown(message["content"])
    question = st.chat_input("Ask about accounts, cases or signals")
    if question:
        answer = FraudDetectionChatbot().get_response(question, st.session_state.data)
        history += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        st.rerun()


def audit_trail():
    st.title("Audit trail")
    entries = audit.entries()
    if not entries:
        st.info("No decisions recorded yet. Open a case file and record one.")
        return
    if audit.verify():
        st.success(f"Hash chain verified: {len(entries)} decision(s), no tampering detected.")
    else:
        st.error("Hash chain is broken. The log was edited outside the application.")
    st.dataframe(pd.DataFrame(entries)[["time", "case_id", "decision", "reason", "analyst", "hash"]],
                 hide_index=True, width="stretch")


def main():
    st.logo(LOGO, size="large")
    page = st.navigation([
        st.Page(overview, title="Overview", icon=":material/dashboard:", default=True),
        st.Page(case_file, title="Case file", icon=":material/folder_open:"),
        st.Page(network, title="Network explorer", icon=":material/hub:"),
        st.Page(evaluation, title="Evaluation", icon=":material/science:"),
        st.Page(assistant, title="Assistant", icon=":material/chat:"),
        st.Page(audit_trail, title="Audit trail", icon=":material/verified_user:"),
    ])
    st.session_state.data = sidebar()
    page.run()


if __name__ == "__main__":
    main()
