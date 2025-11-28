import json
from pathlib import Path
from agents.base_agent import BaseAgent

class PlannerAgent(BaseAgent):
    """
    使用 LLM 基于 meta.json 动态决策需要运行的 Agents，并生成 plan.json。
    注意：plan.json 不内嵌完整 meta，仅写路径与简要摘要。
    """

    # 给 LLM 的可用 Agent 列表（名字要与 AgentManager.available_agents 对齐）
    _AGENT_LIBRARY = [
        "FrontendAgent",   # 生成前端 HTML/CSS/JS
        "ValidatorAgent",  # 校验前后端文件、语义一致性
       # "TestAgent"        # ✅ 用新的 TestAgent 替换 TestGenAgent
    ]

    def plan(self, meta: dict, config: dict) -> dict:
        Path("outputs").mkdir(parents=True, exist_ok=True)

        # 让 LLM 基于 meta 决策流水线
        llm_prompt = f"""
你是一名资深软件架构调度员。下面是 meta.json 的结构化需求，请分析后决定本次流水线需要执行哪些 Agent，以及顺序。
仅能从以下可用 Agent 列表中选择，并给出充分理由（notes）：
{json.dumps(self._AGENT_LIBRARY, ensure_ascii=False)}

【meta.json】
{json.dumps(meta, ensure_ascii=False, indent=2)}

输出严格 JSON（不要解释文本），格式：
{{
  "agents_to_run": ["FrontendAgent","ValidatorAgent","TestAgent"],
  "notes": "为什么选择/排除某些 Agent"
}}
"""
        # 与 LLM 交互，生成 decision
        resp = self.chat_json(llm_prompt)
        try:
            decision = json.loads(resp)
        except Exception:
            # 兜底：若 LLM 输出非 JSON，使用默认最小链路
            decision = {
                "agents_to_run": ["FrontendAgent", "ValidatorAgent", "TestAgent"],
                "notes": "LLM 输出异常，采用默认最小链路。"
            }

        # 过滤非法 agent 名以避免加载错误
        agents_to_run = [a for a in decision.get("agents_to_run", []) if a in self._AGENT_LIBRARY]
        if not agents_to_run:
            agents_to_run = ["FrontendAgent", "ValidatorAgent", "TestAgent"]

        plan = {
            "app_name": meta.get("app_name", "WebApp"),
            "meta_path": "outputs/meta.json",
            "config_path": "outputs/config.json",
            "agents_to_run": agents_to_run,
            "explain": decision.get("notes", ""),
            "artifacts": {
                "frontend_dir": "outputs/frontend",
                "tests_dir": "outputs/tests",
                "logs_dir": "outputs/logs"
            }
        }

        # 保存 plan.json
        Path("outputs/plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        print("✅ 规划已生成 → outputs/plan.json")
        return plan
