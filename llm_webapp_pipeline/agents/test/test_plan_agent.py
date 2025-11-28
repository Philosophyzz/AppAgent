# agents/test/test_plan_agent.py
from agents.base_agent import BaseAgent
from pathlib import Path


class TestPlanAgent(BaseAgent):
    """
    输入:
      - meta.json (需求)
      - frontend code 目录 (HTML/JS)
    输出:
      - 测试计划: 基于需求与界面组件之间的映射
    """

    def run(self, meta: dict, frontend_dir: Path) -> str:
        html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        js = (frontend_dir / "app.js").read_text(encoding="utf-8")

        prompt = f"""
你是一名专业的测试分析师，请根据以下需求元数据(meta.json)和前端页面结构生成测试分析文档。

【需求元数据】
{meta}

【前端 HTML 结构片段】
{html[:2000]}

【JS 交互逻辑片段】
{js[:2000]}

📌 请输出内容：
1. 功能项 → DOM 映射表 (功能、控件、触发方式)
2. 测试覆盖维度建议 (边界值、异常输入、交互回归)
3. 必测核心模块列表
4. 生成 Markdown 文本，不要添加额外解释说明
"""

        return self.chat(prompt)
