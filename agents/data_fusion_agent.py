"""Multi-source data fusion agent — simulates news, weather, port, ERP data."""

import random
from datetime import datetime, timedelta

# Simulated data sources
NEWS_TEMPLATES = [
    {"headline": "台海局势紧张升级，半导体出口面临管制风险", "type": "geo", "location": "台湾", "severity": 8},
    {"headline": "韩国芯片出口政策调整，新增出口审查流程", "type": "geo", "location": "韩国", "severity": 4},
    {"headline": "深圳遭遇台风红色预警，工厂面临停工风险", "type": "natural_disaster", "location": "深圳", "severity": 9},
    {"headline": "上海港因大雾暂停部分船舶进出港", "type": "weather", "location": "上海", "severity": 6},
    {"headline": "国际航运价格持续上涨，运力紧张", "type": "logistics", "location": "全球", "severity": 5},
    {"headline": "芯片原材料价格大幅波动", "type": "supplier", "location": "全球", "severity": 3},
]

WEATHER_ALERTS = [
    {"location": "深圳", "event": "台风橙色预警", "severity": 9, "duration_h": 48},
    {"location": "上海", "event": "大雾黄色预警", "severity": 6, "duration_h": 12},
    {"location": "台湾", "event": "暴雨蓝色预警", "severity": 4, "duration_h": 24},
    {"location": "韩国", "event": "无预警", "severity": 0, "duration_h": 0},
]

PORT_STATUS = [
    {"port": "上海港", "congestion_level": 0.7, "vessels_waiting": 15, "delay_days": 2.5},
    {"port": "深圳港", "congestion_level": 0.3, "vessels_waiting": 5, "delay_days": 0.5},
    {"port": "高雄港", "congestion_level": 0.5, "vessels_waiting": 10, "delay_days": 1.5},
    {"port": "釜山港", "congestion_level": 0.2, "vessels_waiting": 3, "delay_days": 0.3},
]

ERP_INVENTORY = [
    {"node": "TSMC", "item": "芯片晶圆", "current": 800, "safety_stock": 300, "status": "正常"},
    {"node": "Samsung_KR", "item": "芯片晶圆", "current": 600, "safety_stock": 250, "status": "正常"},
    {"node": "Foxconn_SZ", "item": "组装件", "current": 400, "safety_stock": 200, "status": "正常"},
    {"node": "SH_Warehouse", "item": "成品", "current": 350, "safety_stock": 150, "status": "正常"},
    {"node": "BJ_Retail", "item": "成品", "current": 60, "safety_stock": 30, "status": "正常"},
]


class DataFusionAgent:
    """融合多源异构数据，输出统一异常告警。"""

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)
        self.fusion_log = []

    def fetch_external_data(self) -> dict:
        """Simulate fetching from multiple external sources."""
        # Randomly activate 1-3 news events
        active_news = self.rng.sample(NEWS_TEMPLATES, k=self.rng.randint(1, 3))
        active_weather = [w for w in WEATHER_ALERTS if w["severity"] > 3]
        active_ports = PORT_STATUS
        active_erp = ERP_INVENTORY.copy()

        # Add random inventory anomaly
        anomaly_node = self.rng.choice(active_erp)
        if self.rng.random() < 0.4:
            anomaly_node["current"] = int(anomaly_node["safety_stock"] * self.rng.uniform(0.3, 0.7))
            anomaly_node["status"] = "缺货预警"

        return {
            "timestamp": datetime.now().isoformat(),
            "news": active_news,
            "weather": active_weather,
            "ports": active_ports,
            "erp_inventory": active_erp,
        }

    def detect_anomalies(self, data: dict) -> list:
        """Threshold-based and keyword-based anomaly detection."""
        anomalies = []

        # News anomalies — severity >= 6
        for n in data.get("news", []):
            if n["severity"] >= 6:
                anomalies.append({
                    "source": "新闻舆情",
                    "type": n["type"],
                    "location": n["location"],
                    "severity": n["severity"],
                    "content": n["headline"],
                })

        # Weather anomalies — severity >= 6
        for w in data.get("weather", []):
            if w["severity"] >= 6:
                anomalies.append({
                    "source": "气象预警",
                    "type": "natural_disaster",
                    "location": w["location"],
                    "severity": w["severity"],
                    "content": f'{w["event"]}，预计持续{w["duration_h"]}小时',
                })

        # Port congestion — congestion > 0.5
        for p in data.get("ports", []):
            if p["congestion_level"] > 0.5:
                anomalies.append({
                    "source": "港口数据",
                    "type": "logistics",
                    "location": p["port"],
                    "severity": int(p["congestion_level"] * 10),
                    "content": f'拥堵指数{p["congestion_level"]:.0%}，{p["vessels_waiting"]}艘等待，延误{p["delay_days"]}天',
                })

        # ERP inventory — below safety stock
        for inv in data.get("erp_inventory", []):
            if inv["current"] < inv["safety_stock"]:
                anomalies.append({
                    "source": "ERP库存",
                    "type": "inventory",
                    "location": inv["node"],
                    "severity": int((1 - inv["current"] / inv["safety_stock"]) * 10),
                    "content": f'{inv["item"]}库存{inv["current"]}，低于安全库存{inv["safety_stock"]}',
                })

        self.fusion_log.append({"timestamp": data["timestamp"], "anomalies": len(anomalies)})
        return anomalies

    def run(self) -> list:
        """Execute full fusion pipeline: fetch → detect → return anomalies."""
        raw_data = self.fetch_external_data()
        return self.detect_anomalies(raw_data)
