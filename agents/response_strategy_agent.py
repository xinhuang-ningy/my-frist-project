"""Response strategy agent — generates and scores response plans.

Uses weighted multi-criteria scoring. Weights are adjustable via human feedback.
"""

from copy import deepcopy

STRATEGY_TEMPLATES = {
    "alt_supplier": {
        "name": "替代供应商方案",
        "description_tpl": "将{source}的采购量切换到{target}，减少单一来源依赖",
        "cost_estimate": 150,
        "time_days": 5,
        "risk_reduction": 0.6,
    },
    "route_reroute": {
        "name": "路线优化方案",
        "description_tpl": "绕开{source}，通过备用路线从{target}运输",
        "cost_estimate": 80,
        "time_days": 3,
        "risk_reduction": 0.5,
    },
    "inventory_rebalance": {
        "name": "库存调拨方案",
        "description_tpl": "从邻近节点调拨库存至受影响的{source}区域",
        "cost_estimate": 50,
        "time_days": 2,
        "risk_reduction": 0.4,
    },
}

# Alternative nodes for mapping
ALT_SUPPLIERS = {
    "TSMC": "Samsung_KR",
    "Samsung_KR": "TSMC",
    "Foxconn_SZ": "SH_Warehouse",
    "SH_Warehouse": "SH_DC",
    "SH_DC": "SH_Warehouse",
    "BJ_Retail": "GZ_Retail",
    "GZ_Retail": "BJ_Retail",
}


class ResponseStrategyAgent:
    """基于多准则评分生成多套应急方案。"""

    def __init__(self):
        # Weights: cost_low, time_low, risk_reduction_high
        self.weights = {"cost": 0.3, "time": 0.3, "risk_reduction": 0.4}

    def generate_strategies(self, risks: list, impacts: list) -> list:
        """Generate 3 types of strategies for the given risks and impacts."""
        strategies = []
        affected_nodes = set()
        for risk in risks:
            affected_nodes.update(risk.get("affected_nodes", []))

        for node in affected_nodes:
            alt_node = ALT_SUPPLIERS.get(node, "备用节点")

            for stype, tpl in STRATEGY_TEMPLATES.items():
                strat = deepcopy(tpl)
                strat["type"] = stype
                strat["target_node"] = node
                strat["alt_node"] = alt_node
                strat["description"] = tpl["description_tpl"].format(
                    source=node, target=alt_node
                )

                # Calculate composite score
                cost_score = (200 - strat["cost_estimate"]) / 200 * 100  # lower cost = higher score
                time_score = (10 - strat["time_days"]) / 10 * 100       # less time = higher score
                risk_score = strat["risk_reduction"] * 100              # higher reduction = higher score

                strat["score"] = round(
                    self.weights["cost"] * cost_score
                    + self.weights["time"] * time_score
                    + self.weights["risk_reduction"] * risk_score,
                    1,
                )
                strategies.append(strat)

        strategies.sort(key=lambda s: s["score"], reverse=True)
        return strategies

    def update_weights(self, feedback: dict):
        """Update scoring weights based on human feedback.

        feedback example: {"prefer_low_cost": True, "prefer_fast": False}
        """
        if feedback.get("prefer_low_cost"):
            self.weights["cost"] = min(0.6, self.weights["cost"] + 0.1)
            self.weights["time"] = max(0.1, self.weights["time"] - 0.05)
            self.weights["risk_reduction"] = max(0.1, self.weights["risk_reduction"] - 0.05)
        if feedback.get("prefer_fast"):
            self.weights["time"] = min(0.6, self.weights["time"] + 0.1)
            self.weights["cost"] = max(0.1, self.weights["cost"] - 0.05)
            self.weights["risk_reduction"] = max(0.1, self.weights["risk_reduction"] - 0.05)
        if feedback.get("prefer_safe"):
            self.weights["risk_reduction"] = min(0.6, self.weights["risk_reduction"] + 0.1)
            self.weights["cost"] = max(0.1, self.weights["cost"] - 0.05)
            self.weights["time"] = max(0.1, self.weights["time"] - 0.05)

        total = sum(self.weights.values())
        for k in self.weights:
            self.weights[k] = round(self.weights[k] / total, 2)
