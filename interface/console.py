"""Decision console — human-machine collaborative interface."""

import json
import os

FEEDBACK_FILE = "feedback_memory.json"

SEPARATOR = "=" * 72
THIN = "-" * 72

CATEGORY_ICONS = {
    "geo": "[地缘政治]",
    "natural_disaster": "[自然灾害]",
    "logistics": "[物流中断]",
    "inventory": "[库存短缺]",
    "supplier": "[供应商]",
}

STRATEGY_ICONS = {
    "alt_supplier": "替代供应商",
    "route_reroute": "路线优化",
    "inventory_rebalance": "库存调拨",
}


def _ascii_bar(value: float, width: int = 20) -> str:
    filled = int(value * width)
    return "#" * filled + "." * (width - filled)


def load_feedback_memory() -> dict:
    if os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_feedback_memory(memory: dict):
    with open(FEEDBACK_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


class DecisionConsole:
    """人机协同决策界面——展示风险、影响、方案，接收反馈。"""

    def __init__(self):
        self.feedback_memory = load_feedback_memory()

    def display_header(self):
        print(f"\n{SEPARATOR}")
        print("        供应链风险智能预警与决策系统")
        print(SEPARATOR)

    def display_risks(self, risks: list):
        print(f"\n  [I] 风险识别结果 ({len(risks)} 条)")
        print(f"  {THIN}")
        if not risks:
            print("  当前无高风险事件。")
            return
        for i, r in enumerate(risks, 1):
            icon = CATEGORY_ICONS.get(r["category"], "[未知]")
            bar = _ascii_bar(r["severity"] / 10)
            print(f"  {i}. {icon} {r['category_label']}  |  严重度: {r['severity']}/10 {bar}")
            print(f"     来源: {r['source']}  |  位置: {r['location']}")
            print(f"     事件: {r['content']}")
            print(f"     影响节点: {', '.join(r['affected_nodes']) if r['affected_nodes'] else '无'}")
            print()

    def display_impact(self, impacts: list):
        print(f"\n  [II] 影响传播分析")
        print(f"  {THIN}")
        if not impacts:
            print("  无传播影响。")
            return
        for imp in impacts:
            print(f"  * 风险源: {imp['source_node']} ({imp['source_location']})")
            print(f"    初始中断概率: {imp['initial_prob']:.0%}")
            print(f"    下游影响路径:")
            if not imp["downstream"]:
                print("      无下游节点")
            for d in imp["downstream"][:5]:  # top 5
                bar = _ascii_bar(d["disruption_prob"])
                print(f"      {d['path']}")
                print(f"      中断概率: {d['disruption_prob']:.1%} {bar}")
                print(f"      运输方式: {d['route']}  |  交付周期: {d['lead_time_days']}天")
            print()

    def display_strategies(self, strategies: list):
        print(f"\n  [III] 应对策略方案 (Top {min(5, len(strategies))})")
        print(f"  {THIN}")
        if not strategies:
            print("  暂无可用方案。")
            return
        for i, s in enumerate(strategies[:5], 1):
            stype = STRATEGY_ICONS.get(s["type"], s["type"])
            score_bar = _ascii_bar(s["score"] / 100)
            print(f"  {i}. [{stype}] {s['name']}  |  综合评分: {s['score']:.0f}/100 {score_bar}")
            print(f"     方案描述: {s['description']}")
            print(f"     目标节点: {s['target_node']}  →  备选: {s['alt_node']}")
            print(f"     预估成本: {s['cost_estimate']}万元  |  恢复时间: {s['time_days']}天  |  风险降低: {s['risk_reduction']:.0%}")
            print()

    def display_weights(self, weights: dict):
        print(f"  当前评分权重: 成本={weights['cost']:.0%} | 时间={weights['time']:.0%} | 风险降低={weights['risk_reduction']:.0%}")
        print()

    def get_decision(self) -> dict:
        """Collect human decision and feedback."""
        print(f"  {THIN}")
        print("  >> 请选择操作:")
        print("     [1] 采纳方案1并给定反馈偏好")
        print("     [2] 采纳方案2并给定反馈偏好")
        print("     [3] 采纳方案3并给定反馈偏好")
        print("     [s] 跳过（使用默认权重）")
        print("     [q] 退出系统")
        choice = input("\n  请输入: ").strip()

        if choice in ("1", "2", "3"):
            print("  >> 您的优化偏好（输入对应的数字):")
            print("     [1] 倾向低成本")
            print("     [2] 倾向快速恢复")
            print("     [3] 倾向风险最小化")
            pref = input("  请输入偏好: ").strip()
            return {
                "selected": int(choice),
                "prefer_low_cost": pref == "1",
                "prefer_fast": pref == "2",
                "prefer_safe": pref == "3",
            }
        elif choice == "s":
            return {"selected": -1}
        else:
            return {"quit": True}

    def apply_feedback(self, feedback: dict, agent):
        """Apply human feedback to update agent weights."""
        if feedback.get("quit"):
            return
        if feedback.get("selected", -1) > 0:
            agent.update_weights(feedback)
            self.feedback_memory["last_weights"] = agent.weights.copy()
            save_feedback_memory(self.feedback_memory)
            print(f"\n  [OK] 权重已更新:", agent.weights)
