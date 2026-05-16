"""Impact propagation agent — BFS-based disruption probability reasoning."""

from collections import deque

import networkx as nx

from supply_chain_system.models.supply_chain import get_downstream_nodes


class ImpactPropagationAgent:
    """基于图神经网络思想的长链推理——简化版用 BFS + 概率衰减。"""

    def __init__(self):
        self.impact_report = []

    def propagate(self, G: nx.DiGraph, risks: list) -> list:
        """For each risk's affected nodes, propagate disruption downstream."""
        results = []

        for risk in risks:
            for start_node in risk.get("affected_nodes", []):
                if start_node not in G:
                    continue

                start_prob = risk["severity"] / 10.0  # Initial disruption probability
                node_impacts = self._bfs_propagate(G, start_node, start_prob)
                results.append({
                    "risk_id": risk["id"],
                    "risk_type": risk["category_label"],
                    "source_node": start_node,
                    "source_location": risk["location"],
                    "initial_prob": round(start_prob, 2),
                    "downstream": node_impacts,
                })

        self.impact_report = results
        return results

    def _bfs_propagate(self, G: nx.DiGraph, start: str, initial_prob: float) -> list:
        """BFS from start node, computing disruption probability at each step.

        P(child) = P(parent) * (1 - edge_reliability) = P(parent) * vulnerability_factor
        """
        downstream = []
        visited = {start}
        queue = deque([(start, initial_prob, [start])])

        while queue:
            cur, cur_prob, path = queue.popleft()
            for _, nxt in G.out_edges(cur):
                if nxt in visited:
                    continue
                visited.add(nxt)

                edge = G.edges[cur, nxt]
                reliability = edge.get("reliability", 0.9)
                # Disruption probability increases as reliability decreases
                vulnerability = 1 - reliability
                child_prob = round(min(1.0, cur_prob + (1 - cur_prob) * vulnerability * 2), 4)

                new_path = path + [nxt]
                downstream.append({
                    "node": nxt,
                    "disruption_prob": child_prob,
                    "path": " → ".join(new_path),
                    "lead_time_days": edge.get("lead_time", 0),
                    "route": edge.get("route", "未知"),
                })
                queue.append((nxt, child_prob, new_path))

        downstream.sort(key=lambda d: d["disruption_prob"], reverse=True)
        return downstream

    def get_top_vulnerable(self, n: int = 5) -> list:
        """Return top N most vulnerable nodes across all impact paths."""
        all_nodes = []
        for impact in self.impact_report:
            for d in impact.get("downstream", []):
                all_nodes.append({
                    "risk_id": impact["risk_id"],
                    "node": d["node"],
                    "disruption_prob": d["disruption_prob"],
                    "path": d["path"],
                })
        all_nodes.sort(key=lambda x: x["disruption_prob"], reverse=True)
        return all_nodes[:n]
