import sys
import json
import os
from pathlib import Path

from agents.extractor_agent import ExtractorAgent
from agents.planner_agent import PlannerAgent
from agents.agent_manager import AgentManager
from agents.testing_agent import TestingAgent
from utils.pdf_reader import parse_pdf

def main(pdf_path):
    print(f"📄 解析需求文档: {pdf_path}")
    text = parse_pdf(pdf_path)

    # 1) 抽取 → meta.json
    meta = ExtractorAgent().run(text)
    Path("outputs").mkdir(parents=True, exist_ok=True)
    Path("outputs/meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2) 可选配置
    config_path = Path("outputs/config.json")
    config = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}

    # 3) 规划（由大模型分析 meta，动态选择 agents_to_run）→ plan.json
    planner = PlannerAgent()
    _ = planner.plan(meta, config)  # 内部会写 outputs/plan.json

    # 4) 执行生成任务（HTML/CSS/JS）
    AgentManager().run_plan("outputs/plan.json")

    # 5) 启动测试阶段
    print("\n🧪 启动自动化测试阶段...")
    # api_key = os.getenv("API_KEY")  # 从环境变量中读取
    # if not api_key:
    #     print("⚠️ 未检测到 API_KEY 环境变量，请设置后重试。")
    #     return

    tester = TestingAgent(api_key="sk-UllkCBW36xGGCjyYxdnVFesqiO9BBvobg3i6VP1OJXEAabz7", base_url="https://tb.api.mkeai.com/v1/chat/completions")
    tester.run(work_dir="outputs/frontend")
    print(f"\n✅ 测试结果已生成！报告位置：outputs/tests/test_report.txt")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ 请提供 PDF 文件路径作为参数！")
    else:
        try:
            main(sys.argv[1])
        except Exception as e:
            import traceback
            print("❌ 运行出错：")
            traceback.print_exc()
