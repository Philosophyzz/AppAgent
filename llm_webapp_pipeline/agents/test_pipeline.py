# agents/test_pipeline.py
from pathlib import Path
from agents.test.test_plan_agent import TestPlanAgent
from agents.test.test_case_agent import TestCaseAgent
from agents.test.test_runner_agent import TestRunnerAgent


class TestAgent:
    """
    三阶段测试流水线：
    1️⃣ TestPlanAgent：读取 meta.json + HTML/JS 分析 → 输出测试分析文档
    2️⃣ TestCaseAgent：根据功能映射 + DOM生成测试用例 (Markdown)
    3️⃣ TestRunnerAgent：执行测试用例，输出结果 json
    """
    def generate(self, plan: dict):
        print("\n🧪 TestAgent: 启动三阶段测试生成流程")

        meta = plan.get("meta", {})
        frontend_dir = Path(plan.get("frontend_output_dir", "outputs/frontend")).resolve()
        test_output = Path("outputs/tests")
        test_output.mkdir(parents=True, exist_ok=True)

        # 1️⃣ 生成测试分析文档
        test_plan = TestPlanAgent().run(meta, frontend_dir)
        (test_output / "test_plan.md").write_text(test_plan, encoding="utf-8")
        print("✅ 测试计划已生成")

        # 2️⃣ 生成测试用例
        test_cases = TestCaseAgent().run(test_plan, frontend_dir)
        (test_output / "test_cases.md").write_text(test_cases, encoding="utf-8")
        print("✅ 测试用例已生成")

        # 3️⃣ 执行测试（可本地模拟或调用 Chrome/Puppeteer）
        test_results = TestRunnerAgent().run(frontend_dir, test_cases)
        (test_output / "test_results.json").write_text(test_results, encoding="utf-8")
        print(f"✅ 测试执行完成 → {test_output}")
