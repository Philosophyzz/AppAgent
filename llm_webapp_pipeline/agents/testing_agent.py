from .base_agent import BaseAgent
from pathlib import Path
import json, subprocess, os, re, traceback
import textwrap

class TestingAgent(BaseAgent):
    """
    🧪 自动测试 Agent
    从 meta.json 与源代码生成测试计划与 Jest 测试脚本，并执行测试。
    增强调试版：包含详细的阶段打印、输入输出路径、LLM返回内容摘要等。
    """

    def __init__(self, api_key=None, base_url="https://tb.api.mkeai.com/v1/chat/completions"):
        super().__init__()
        os.makedirs("outputs/tests", exist_ok=True)
        self.api_key = api_key
        self.base_url = base_url

    # =========================================================
    # 主执行流程
    # =========================================================
    def run(self, work_dir="outputs/frontend"):
        print("\n==============================")
        print("🧪 启动 TestingAgent 测试流程（单元 & 集成）")
        print("==============================")

        meta = json.loads(Path("outputs/meta.json").read_text(encoding="utf-8"))
        html = Path(f"{work_dir}/index.html").read_text(encoding="utf-8")
        js = Path(f"{work_dir}/app.js").read_text(encoding="utf-8")

        # 1️⃣ 单元测试
        print("\n🔹 阶段一：生成单元测试 ...")
        unit_plan = self._generate_test_plan(meta, html, js, test_type="unit")
        Path("outputs/tests/test_plan_unit.json").write_text(
            json.dumps(unit_plan, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        unit_code = self._generate_unit_tests(unit_plan, html, js)
        Path("outputs/tests/unit.test.js").write_text(unit_code, encoding="utf-8")
        unit_report = self._run_jest_tests("outputs/tests/unit.test.js", "outputs/tests/report_unit.txt")

        # 2️⃣ 集成测试
        print("\n🔹 阶段二：生成集成测试 ...")
        integration_plan = self._generate_test_plan(meta, html, js, test_type="integration")
        Path("outputs/tests/test_plan_integration.json").write_text(
            json.dumps(integration_plan, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        integration_code = self._generate_integration_tests(integration_plan, html, js)
        Path("outputs/tests/integration.test.js").write_text(integration_code, encoding="utf-8")
        integration_report = self._run_jest_tests("outputs/tests/integration.test.js", "outputs/tests/report_integration.txt")

        print("\n==============================")
        print("✅ 测试流程执行完毕！")
        print("==============================")
        return {
            "unit": {"plan": unit_plan, "report": unit_report},
            "integration": {"plan": integration_plan, "report": integration_report},
        }

    # =========================================================
    # 阶段一：生成测试计划（结构化描述）
    # =========================================================
    def _generate_test_plan(self, meta, html, js, test_type="unit"):
        print(f"🧠 调用 LLM 生成 {test_type} 测试计划中...")
        prompt = f"""
你是资深前端测试工程师，请根据以下系统描述生成测试计划。

【类型】{test_type}
- 如果是 unit：关注函数逻辑、元素存在性、单步操作；
- 如果是 integration：关注用户完整操作流程（如导出、上传、表单提交）。

【系统结构】
{json.dumps(meta, ensure_ascii=False, indent=2)}

【HTML】
{html[:1500]}

【JS】
{js[:1500]}

输出 JSON 格式：
{{
  "test_scope": "测试范围描述",
  "test_items": [
    {{
      "name": "测试项名称",
      "target": "对应函数或流程",
      "type": "{test_type}",
      "steps": ["测试步骤1", "测试步骤2"],
      "expected": "预期结果"
    }}
  ]
}}
"""
        response = self.chat_json(prompt)
        return json.loads(response)

    # =========================================================
    # 单元测试生成函数
    # =========================================================
    def _generate_unit_tests(self, plan, html, js):
        ids = re.findall(r'id="([^"]+)"', html)
        roles = re.findall(r'data-role="([^"]+)"', html)
        # print(f"🧩 检测到 HTML 元素 ID: {ids}")
        # print(f"🧩 检测到 data-role: {roles}")
        prompt = textwrap.dedent(f"""
    你是一名专业的前端测试工程师。
    以下是系统页面的结构与源代码，请生成完整可运行的单元测试 Jest 测试文件。

    页面中检测到的元素：
    ID 列表：{ids}
    data-role 列表：{roles}

    【HTML 源码】
    {json.dumps(html[:2000], ensure_ascii=False)}

    【JS 源码】
    {json.dumps(js[:2000], ensure_ascii=False)}

    【测试目标】
    1. 每个重要元素 (id 或 data-role) 都应有一个独立 test()；
    2. 每个按钮需验证存在性与文本内容；
    3. 每个输入框需模拟输入并验证状态变化；
    4. 模拟 localStorage 行为；
    5. 所有测试在 jsdom 环境下执行；
    6. 输出为完整可运行的 Jest JavaScript 代码，无解释或注释。

    请在生成的 Jest 代码中添加如下定义，以支持 jsdom 环境：
    global.prompt = jest.fn(() => "mocked-input");
    global.alert = jest.fn();
    global.confirm = jest.fn(() => true);

    【输出格式】
    /**
     * @jest-environment jsdom
     */
    import fs from "fs";
    import path from "path";

    describe("前端功能测试", () => {{
      let appCode;

      beforeAll(() => {{
        const html = fs.readFileSync(path.resolve(__dirname, "../frontend/index.html"), "utf8");
        document.documentElement.innerHTML = html.toString();
        appCode = fs.readFileSync(path.resolve(__dirname, "../frontend/app.js"), "utf8");
        eval(appCode);
      }});

      // 以下生成多个独立 test()，模拟 DOM 操作与 localStorage。
    }});
    """)

        return self.chat(prompt)

    # =========================================================
    # 集成测试生成函数
    # =========================================================
    def _generate_integration_tests(self, plan, html, js):
        """
        集成测试生成函数（新版）
        模仿 Note-App 集成测试结构，按 HTML 元素 ID 生成精确交互测试。
        """
        print("🧠 调用 LLM 生成高粒度集成测试脚本中...")

        # 1️⃣ 提取 id 和 data-role 元素
        ids = re.findall(r'id="([^"]+)"', html)
        roles = re.findall(r'data-role="([^"]+)"', html)
        # print(f"🧩 检测到 HTML 元素 ID: {ids}")
        # print(f"🧩 检测到 data-role: {roles}")

        # 2️⃣ 构建提示词
        prompt = textwrap.dedent(f"""
        你是一名专业前端 QA 工程师。
        请根据以下 HTML 与 JS 代码，编写一个完整的 Jest 集成测试文件。
        要求模仿如下风格的粒度与结构：
        - 使用 jsdom 环境；
        - beforeAll 加载 HTML 和 JS 文件；
        - 所有 DOM 操作均使用 document.getElementById；
        - 每个重要功能（如新建、保存、删除、导出）生成独立 test()；
        - 模拟按钮点击、输入框赋值、localStorage 操作；
        - 输出必须是完整、可运行的 Jest 测试 JavaScript 文件；
        - 不得输出解释、注释或 Markdown；
        - 代码结构需与以下模板匹配：

        ------------------【Jest 模板示例】------------------
        /**
        * @jest-environment jsdom
        */

        import fs from "fs";
        import path from "path";
        import {{ TextEncoder, TextDecoder }} from "util";
        global.TextEncoder = TextEncoder;
        global.TextDecoder = TextDecoder;

        describe("Note-App 集成功能测试", () => {{
        let appCode;

        beforeAll(() => {{
            const html = fs.readFileSync(path.resolve(__dirname, "../frontend/index.html"), "utf8");
            document.documentElement.innerHTML = html.toString();
            appCode = fs.readFileSync(path.resolve(__dirname, "../frontend/app.js"), "utf8");
            eval(appCode);
        }});

        test("页面结构完整性检查", () => {{
            expect(document.getElementById("note-list-section")).not.toBeNull();
            expect(document.getElementById("editor-section")).not.toBeNull();
        }});

        test("模拟保存逻辑", () => {{
            const saveBtn = document.getElementById("save-note-btn");
            expect(saveBtn).not.toBeNull();
            saveBtn.click();
        }});
        }});
        ----------------------------------------------------

        【页面元素 ID 列表】
        {ids}

        【系统功能规划（摘自测试计划）】
        {json.dumps(plan, ensure_ascii=False, indent=2)}

        【HTML 源码】
        {json.dumps(html[:2000], ensure_ascii=False)}

        【JS 源码】
        {json.dumps(js[:2000], ensure_ascii=False)}

        请严格按上述结构与模板风格生成完整可运行的 Jest 测试代码。
        确保：
        1. 每个 ID 对应一个独立 test；
        2. 若检测到“export”、“delete”、“save”、“new”等关键词，请生成相应的交互测试；
        3. 所有元素必须通过 document.getElementById(id) 访问；
        4. localStorage 行为必须被模拟与断言；
        5. 输出纯 JavaScript 代码，不要有任何说明或注释。

        请在生成的 Jest 代码中添加如下定义，以支持 jsdom 环境：
        global.prompt = jest.fn(() => "mocked-input");
        global.alert = jest.fn();
        global.confirm = jest.fn(() => true);
        """)

        # 3️⃣ 调用模型
        # print("📤 Jest 集成测试生成 prompt 前 500 字符：")
        # print(prompt[:500])

        try:
            result = self.chat(prompt)
            # print("📥 LLM 返回前 300 字符：")
            # print(result[:300])
            return result
        except Exception as e:
            print("⚠️ 集成测试生成失败：", e)
            return "// Jest 集成测试生成失败"


    # =========================================================
    # 阶段三：运行 Jest 并收集结果
    # =========================================================
    def _run_jest_tests(self, test_file, report_path):
        print(f"🧩 运行 Jest 测试文件：{test_file}")
        try:
            cmd = ["npx", "jest", test_file, "--json", f"--outputFile={report_path.replace('.txt', '.json')}"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            Path(report_path).write_text(result.stdout + result.stderr, encoding="utf-8")
            print(f"✅ 测试完成，结果输出到：{report_path}")
            return result.stdout
        except Exception as e:
            print("❌ Jest 执行出错：", e)
            return f"❌ Jest 执行出错：{e}"
