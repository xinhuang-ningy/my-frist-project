"""Supply Chain Risk Intelligent Early Warning & Decision System — Entry Point."""

import sys
import os
import io

# Fix Windows GBK encoding issues
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from supply_chain_system.models.supply_chain import build_demo_chain
from supply_chain_system.agents.data_fusion_agent import DataFusionAgent
from supply_chain_system.agents.risk_identification_agent import RiskIdentificationAgent
from supply_chain_system.agents.impact_propagation_agent import ImpactPropagationAgent
from supply_chain_system.agents.response_strategy_agent import ResponseStrategyAgent
from supply_chain_system.interface.console import DecisionConsole, load_feedback_memory


def main():
    console = DecisionConsole()
    console.display_header()

    # ── Layer 1: Data Fusion ──────────────────────────────────
    print("\n[Layer 1] 多源异构数据融合...")
    fusion = DataFusionAgent()
    anomalies = fusion.run()
    print(f"  抓取完成，检测到 {len(anomalies)} 条异常。")

    # ── Layer 2: Risk Identification ──────────────────────────
    print("\n[Layer 2] 风险识别分析...")
    risk_agent = RiskIdentificationAgent()
    risks = risk_agent.run(anomalies)
    console.display_risks(risks)

    # ── Layer 3: Impact Propagation ───────────────────────────
    print("[Layer 3] 影响传播推理...")
    G = build_demo_chain()
    impact_agent = ImpactPropagationAgent()
    impacts = impact_agent.propagate(G, risks)
    console.display_impact(impacts)

    # ── Layer 4: Response Strategy Generation ─────────────────
    print("[Layer 4] 应对策略生成...")
    strategy_agent = ResponseStrategyAgent()
    # Restore previous weights if available
    memory = load_feedback_memory()
    if "last_weights" in memory:
        strategy_agent.weights = memory["last_weights"]
    strategies = strategy_agent.generate_strategies(risks, impacts)
    console.display_weights(strategy_agent.weights)
    console.display_strategies(strategies)

    # ── Layer 5: Human-Machine Decision Loop ──────────────────
    print("[Layer 5] 人机协同决策")
    feedback = console.get_decision()
    if feedback.get("quit"):
        print("\n  系统已退出。\n")
        return
    console.apply_feedback(feedback, strategy_agent)

    # ── Summary ───────────────────────────────────────────────
    print(f"\n{'=' * 72}")
    print("  决策闭环完成。系统已记录反馈，下次运行将调整评分权重。")
    print(f"  {'=' * 72}\n")


if __name__ == "__main__":
    main()
