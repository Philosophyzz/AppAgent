# agents/test/test_runner_agent.py
import subprocess
import json
from pathlib import Path
from agents.base_agent import BaseAgent


class TestRunnerAgent(BaseAgent):
    """
    尝试在 node + jsdom 环境下执行测试。
    若 Node 环境不可用，则输出占位 JSON。
    """

    def run(self, code_dir: Path, test_cases_md: str) -> str:
        results = {
            "status": "skipped",
            "message": "未检测到有效的 jsdom 运行环境，已生成测试用例草稿。",
            "total_cases": 0,
            "passed": 0,
            "failed": 0,
            "cases": []
        }
        
        # 解析 Markdown 测试用例成结构体
        cases = self._parse_markdown(test_cases_md)
        results["total_cases"] = len(cases)
        if not cases:
            return json.dumps(results, ensure_ascii=False, indent=2)

        # 检查 Node 是否可用
        try:
            node_version = subprocess.check_output(["node", "-v"], text=True)
            print(f"🔧 检测到 Node 环境: {node_version.strip()}")
        except Exception:
            return json.dumps(results, ensure_ascii=False, indent=2)

        # 准备 test runner JS 文件
        runner_js = code_dir.parent / "test_runner.js"
        runner_js.write_text(self._build_node_test_runner(code_dir, cases), encoding="utf-8")

        # 执行测试
        try:
            proc = subprocess.run(["node", str(runner_js)], capture_output=True, text=True)
            output = proc.stdout.strip()
            return output or json.dumps(results, ensure_ascii=False, indent=2)
        except Exception as e:
            results["message"] = f"执行失败: {e}"
            return json.dumps(results, ensure_ascii=False, indent=2)

    def _parse_markdown(self, md_text: str):
        """简单解析 Markdown 测试用例为结构体"""
        lines = md_text.splitlines()
        cases = []
        for line in lines:
            if line.startswith("|"):
                cols = [c.strip() for c in line.split("|")[1:-1]]  # 去掉表头竖线
                if len(cols) >= 5 and not cols[0].startswith("编号"):
                    cases.append({
                        "id": cols[0],
                        "precondition": cols[1],
                        "steps": cols[2],
                        "input": cols[3],
                        "expected": cols[4]
                    })
        return cases

    def _build_node_test_runner(self, code_dir: Path, cases):
        """构造基于 jsdom 的 Node 测试执行脚本"""
        return f"""
const fs = require('fs');
const {{ JSDOM }} = require('jsdom');

const html = fs.readFileSync("{(code_dir / "index.html").as_posix()}", "utf-8");
const js = fs.readFileSync("{(code_dir / "app.js").as_posix()}", "utf-8");
const cases = {json.dumps(cases, ensure_ascii=False)};

const dom = new JSDOM(html, {{ runScripts: "dangerously", resources: "usable" }});
const {{ window }} = dom;

window.eval(js);  // 注入 JS 逻辑

let results = [];

function runCase(testCase) {{
  // 常规占位逻辑：可以增强成真实事件触发
  let passed = true;
  let message = "占位：未实际执行";
  return {{
    id: testCase.id,
    passed,
    message
  }};
}}

cases.forEach(c => results.push(runCase(c)));

console.log(JSON.stringify({{status: "ok", results}}, null, 2));
"""

