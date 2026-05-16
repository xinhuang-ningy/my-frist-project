"""Risk identification agent — classifies and scores risk events."""

LOCATION_NODE_MAP = {
    "台湾": ["TSMC"],
    "韩国": ["Samsung_KR"],
    "深圳": ["Foxconn_SZ"],
    "上海": ["SH_Warehouse", "SH_DC"],
    "北京": ["BJ_Retail"],
    "广州": ["GZ_Retail"],
    "上海港": ["SH_Warehouse", "SH_DC"],
    "深圳港": ["Foxconn_SZ"],
    "高雄港": ["TSMC"],
    "釜山港": ["Samsung_KR"],
}

RISK_CATEGORIES = {
    "geo": {"label": "地缘政治风险", "default_severity_boost": 1},
    "natural_disaster": {"label": "自然灾害风险", "default_severity_boost": 0},
    "logistics": {"label": "物流中断风险", "default_severity_boost": 0},
    "inventory": {"label": "库存短缺风险", "default_severity_boost": -1},
    "supplier": {"label": "供应商风险", "default_severity_boost": 0},
}

RISK_COUNTER = 0


def _next_risk_id():
    global RISK_COUNTER
    RISK_COUNTER += 1
    return f"RISK-{RISK_COUNTER:03d}"


class RiskIdentificationAgent:
    """接收融合数据，识别并分类风险事件。"""

    def __init__(self):
        self.identified_risks = []

    def classify(self, anomaly: dict) -> dict:
        """Classify a single anomaly into a risk event."""
        risk_type = anomaly.get("type", "unknown")
        category = RISK_CATEGORIES.get(risk_type, {"label": "未知风险", "default_severity_boost": 0})

        base_severity = anomaly.get("severity", 5)
        adjusted = min(10, max(1, base_severity + category["default_severity_boost"]))

        # Map location to affected nodes
        location = anomaly.get("location", "")
        affected = LOCATION_NODE_MAP.get(location, [])
        # Fallback: if location itself looks like a node ID, use it directly
        if not affected and location:
            affected = [location]

        return {
            "id": _next_risk_id(),
            "category": risk_type,
            "category_label": category["label"],
            "severity": adjusted,
            "location": location,
            "source": anomaly.get("source", "未知"),
            "content": anomaly.get("content", ""),
            "affected_nodes": affected,
            "timestamp": anomaly.get("timestamp", ""),
        }

    def run(self, anomalies: list) -> list:
        """Classify all anomalies and return identified risks, sorted by severity desc."""
        self.identified_risks = [self.classify(a) for a in anomalies]
        self.identified_risks.sort(key=lambda r: r["severity"], reverse=True)
        return self.identified_risks
