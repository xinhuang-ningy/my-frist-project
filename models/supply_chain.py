"""Supply chain graph model — electronics manufacturing demo."""

import networkx as nx

# Node types and their display names
NODE_TYPES = {
    "supplier": "供应商",
    "manufacturer": "制造商",
    "warehouse": "仓库",
    "dc": "分拨中心",
    "retailer": "零售商",
}


def build_demo_chain() -> nx.DiGraph:
    """Build a demo electronics supply chain.

    Taiwan(TSMC) → Shenzhen(Foxconn) → Shanghai(Warehouse) → Shanghai(DC) → Beijing(Retail)
                                                               └→ Guangzhou(Retail)
    Also includes backup supplier in Korea.
    """
    G = nx.DiGraph()

    # ── nodes ───────────────────────────────────────────────
    G.add_node("TSMC", type="supplier", location="台湾", capacity=1000, inventory=800, name="台积电 (芯片)")
    G.add_node("Samsung_KR", type="supplier", location="韩国", capacity=800, inventory=600, name="三星电子 (芯片备选)")
    G.add_node("Foxconn_SZ", type="manufacturer", location="深圳", capacity=900, inventory=400, name="富士康 (组装)")
    G.add_node("SH_Warehouse", type="warehouse", location="上海", capacity=500, inventory=350, name="上海仓")
    G.add_node("SH_DC", type="dc", location="上海", capacity=300, inventory=200, name="上海分拨中心")
    G.add_node("BJ_Retail", type="retailer", location="北京", capacity=100, inventory=60, name="北京零售")
    G.add_node("GZ_Retail", type="retailer", location="广州", capacity=100, inventory=45, name="广州零售")

    # ── edges: (source, target, lead_time_days, reliability, cost_per_unit) ──
    G.add_edge("TSMC", "Foxconn_SZ", lead_time=3, reliability=0.95, cost=120, route="海运")
    G.add_edge("Samsung_KR", "Foxconn_SZ", lead_time=5, reliability=0.90, cost=135, route="海运")
    G.add_edge("Foxconn_SZ", "SH_Warehouse", lead_time=2, reliability=0.92, cost=30, route="陆运")
    G.add_edge("SH_Warehouse", "SH_DC", lead_time=1, reliability=0.98, cost=10, route="市内配送")
    G.add_edge("SH_DC", "BJ_Retail", lead_time=3, reliability=0.88, cost=25, route="陆运")
    G.add_edge("SH_DC", "GZ_Retail", lead_time=2, reliability=0.85, cost=20, route="陆运")

    return G


def get_node_info(G: nx.DiGraph, node_id: str) -> dict:
    return dict(G.nodes[node_id])


def get_downstream_nodes(G: nx.DiGraph, node_id: str) -> list:
    """Return all nodes reachable downstream from node_id (BFS order)."""
    if node_id not in G:
        return []
    try:
        return list(nx.descendants(G, node_id))
    except Exception:
        # fallback: manual BFS
        visited = set()
        queue = [node_id]
        while queue:
            cur = queue.pop(0)
            for _, nxt in G.out_edges(cur):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return list(visited)


def get_supply_path(G: nx.DiGraph, source: str, target: str) -> list:
    """Find a path from source to target."""
    try:
        return nx.shortest_path(G, source=source, target=target)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return []
