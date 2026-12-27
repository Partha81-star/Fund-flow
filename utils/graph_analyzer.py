"""Transaction graph: time-ordered cycles and trails, communities, risk propagation, plots."""
from collections import defaultdict

import networkx as nx
import numpy as np
import pandas as pd
import plotly.graph_objects as go

COLORS = {"HIGH": "#dc2626", "MEDIUM": "#d97706", "LOW": "#64748b", "EXTERNAL": "#111827"}


def build_graph(tx):
    """Directed multigraph: accounts are nodes, each dated transfer is an edge."""
    graph = nx.MultiDiGraph()
    for r in tx.itertuples(index=False):
        graph.add_edge(r.sender, r.receiver, key=r.txn_id, amount=r.amount,
                       timestamp=r.timestamp, channel=r.channel)
    return graph


def _outgoing_index(tx):
    index = {}
    for sender, g in tx.sort_values("timestamp", kind="stable").groupby("sender", sort=False):
        index[sender] = (g["timestamp"].to_numpy(), g["receiver"].to_numpy(),
                         g["amount"].to_numpy(), g["txn_id"].to_numpy())
    return index


def _next_hops(index, account, after, until, lo, hi):
    """Transfers leaving ``account`` in (after, until] with amount in [lo, hi]."""
    if account not in index:
        return
    times, receivers, amounts, ids = index[account]
    for i in range(np.searchsorted(times, after, side="right"),
                   np.searchsorted(times, until, side="right")):
        if lo <= amounts[i] <= hi:
            yield times[i], receivers[i], float(amounts[i]), ids[i]


def find_cycles(tx, max_len=6, window_hours=24, min_amount=25_000, limit=500):
    """Loops where each hop happens after the previous one and carries a similar amount."""
    large = tx[tx["amount"] >= min_amount]
    index = _outgoing_index(large)
    found, seen = [], set()
    window = np.timedelta64(window_hours, "h")

    def walk(origin, node, t, amount, deadline, path, txns):
        for t2, nxt, amt, txn in _next_hops(index, node, t, deadline, 0.7 * amount, 1.05 * amount):
            if len(found) >= limit:
                return
            if nxt == origin and len(path) >= 3:
                key = frozenset(txns + [txn])
                if key not in seen:
                    seen.add(key)
                    found.append({"accounts": path, "txn_ids": txns + [txn]})
            elif nxt not in path and len(path) < max_len:
                walk(origin, nxt, t2, amt, deadline, path + [nxt], txns + [txn])

    senders_who_receive = set(large["receiver"])
    for r in large.sort_values("timestamp", kind="stable").itertuples(index=False):
        if r.sender in senders_who_receive:
            t = r.timestamp.to_datetime64()
            walk(r.sender, r.receiver, t, r.amount, t + window, [r.sender, r.receiver], [r.txn_id])
    return found


def trace_funds(tx, txn_id, max_hops=8, window_hours=24):
    """Follow one payment forward in time (taint-first: received funds are spent first).

    Returns (trail, holdings, external) where ``holdings`` is the traced money still
    sitting in each account and ``external`` is money that left the visible data.
    """
    rows = tx.sort_values("timestamp", kind="stable")
    origin = rows[rows["txn_id"] == txn_id]
    if origin.empty:
        raise KeyError(txn_id)
    origin = origin.iloc[0]
    deadline = origin["timestamp"] + pd.Timedelta(hours=window_hours)
    holdings = defaultdict(float)
    external = defaultdict(float)
    hops = {origin["receiver"]: 1}
    trail = [{**origin.to_dict(), "traced": float(origin["amount"]), "hop": 1}]
    (external if origin["receiver"].startswith("EXT-") else holdings)[origin["receiver"]] += origin["amount"]

    later = rows[(rows["timestamp"] > origin["timestamp"]) & (rows["timestamp"] <= deadline)]
    for r in later.to_dict("records"):
        held = holdings.get(r["sender"], 0.0)
        if held <= 1 or hops[r["sender"]] >= max_hops:
            continue
        moved = min(held, r["amount"])
        holdings[r["sender"]] -= moved
        (external if r["receiver"].startswith("EXT-") else holdings)[r["receiver"]] += moved
        hops.setdefault(r["receiver"], hops[r["sender"]] + 1)
        trail.append({**r, "traced": float(moved), "hop": hops[r["sender"]] + 1})
    return (pd.DataFrame(trail),
            {k: round(v, 2) for k, v in holdings.items() if v > 1},
            {k: round(v, 2) for k, v in external.items() if v > 1})


def communities(tx):
    """Louvain communities on amount-weighted links."""
    pairs = tx.groupby(["sender", "receiver"])["amount"].sum()
    graph = nx.Graph()
    for (s, r), amount in pairs.items():
        previous = graph.get_edge_data(s, r, {}).get("weight", 0)
        graph.add_edge(s, r, weight=previous + amount)
    return nx.community.louvain_communities(graph, weight="weight", seed=42)


def propagate_risk(tx, seeds):
    """Personalised PageRank from high-risk accounts along the direction of money."""
    if not seeds:
        return {}
    pairs = tx.groupby(["sender", "receiver"])["amount"].sum()
    graph = nx.DiGraph()
    graph.add_weighted_edges_from((s, r, a) for (s, r), a in pairs.items())
    start = {n: 1.0 for n in seeds if n in graph}
    if not start:
        return {}
    rank = nx.pagerank(graph, alpha=0.6, personalization=start, weight="weight", dangling=start)
    others = {n: v for n, v in rank.items() if n not in start and v > 1e-6}
    top = max(others.values(), default=1)
    return {n: round(v / top, 3) for n, v in others.items()}


def network_figure(edges, risk, labels=None, height=560):
    """Draw a transfer table. ``risk`` maps account -> level; EXT- nodes are blind spots."""
    labels = labels or {}
    graph = nx.DiGraph()
    for (s, r), g in edges.groupby(["sender", "receiver"]):
        graph.add_edge(s, r, amount=g["amount"].sum(), count=len(g))
    fig = go.Figure()
    if graph.number_of_nodes():
        pos = nx.spring_layout(graph, seed=7, k=1.6 / np.sqrt(graph.number_of_nodes()), iterations=80)
        arrows = []
        for s, r in graph.edges():
            (x0, y0), (x1, y1) = pos[s], pos[r]
            arrows.append(dict(x=x1, y=y1, ax=x0, ay=y0, xref="x", yref="y", axref="x", ayref="y",
                               arrowhead=3, arrowsize=1.1, arrowwidth=1.3, arrowcolor="#94a3b8",
                               standoff=11, startstandoff=11, text=""))
        # Set all arrows at once: adding them one by one is quadratic in Plotly.
        fig.update_layout(annotations=arrows)
        nodes = list(graph.nodes)
        level = ["EXTERNAL" if n.startswith("EXT-") else risk.get(n, "LOW") for n in nodes]
        hover = [f"{labels.get(n, n)}<br>{'Outside this data' if lv == 'EXTERNAL' else lv + ' risk'}"
                 f"<br>In: ₹{graph.in_degree(n, weight='amount'):,.0f}"
                 f"<br>Out: ₹{graph.out_degree(n, weight='amount'):,.0f}" for n, lv in zip(nodes, level)]
        fig.add_trace(go.Scatter(
            x=[pos[n][0] for n in nodes], y=[pos[n][1] for n in nodes],
            mode="markers+text" if len(nodes) <= 40 else "markers",
            text=[labels.get(n, n) for n in nodes], textposition="top center",
            hovertext=hover, hoverinfo="text",
            marker=dict(size=20, color=[COLORS[lv] for lv in level],
                        symbol=["x" if lv == "EXTERNAL" else "circle" for lv in level],
                        line=dict(width=2, color="white"))))
    fig.update_layout(height=height, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
                      plot_bgcolor="white", paper_bgcolor="white",
                      xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig
