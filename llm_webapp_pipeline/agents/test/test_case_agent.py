# agents/test/test_case_agent.py
from agents.base_agent import BaseAgent


class TestCaseAgent(BaseAgent):
    """
    输入:
      - 测试计划 markdown
      - 前端代码 (HTML)
    输出:
      - test_cases.md (包含步骤、输入、期望结果)
    """

    def run(self, test_plan_md: str, frontend_dir):
        html = (frontend_dir / "index.html").read_text(encoding="utf-8")

        prompt = f"""
你是一名全自动测试用例生成器，请根据功能分析文档输出可执行测试用例。

【测试分析文档】
{test_plan_md}

【界面 HTML 结构】
{html[:2000]}

📌 输出规则：
1. 使用 Markdown 表格格式生成测试用例
2. 每个测试用例包含：编号、前置条件、步骤、输入、期望输出
3. 一行一个步骤，可以生成多个用例
4. 不要写解释说明，只输出纯 Markdown
"""

        return self.chat(prompt)
