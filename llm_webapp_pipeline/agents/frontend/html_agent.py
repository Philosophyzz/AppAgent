import json
from agents.base_agent import BaseAgent

class FrontendHTMLAgent(BaseAgent):
    """
    🔧 智能 HTML 结构生成 Agent
    能根据扩展后的 meta.json 生成语义化、模块化 HTML 骨架。
    自动关联模块、页面、组件、交互与数据结构。
    """

    def run(self, meta: dict, plan: dict = None) -> str:
        app_name = meta.get("app_name", "WebApp")
        desc = meta.get("description", "")
        modules = meta.get("modules", [])
        frontend = meta.get("frontend", {})
        backend = meta.get("backend", {})
        database = meta.get("database", {})
        constraints = meta.get("constraints", {}).get("frontend", [])
        inferred = meta.get("inferred_notes", "")

        pages = frontend.get("pages", [])
        components = frontend.get("components", [])
        interactions = frontend.get("interactions", [])
        framework = frontend.get("framework", "HTML5")

        # 🔍 模块汇总信息
        module_summary = "\n".join(
            [f"- {m['name']}: {m.get('desc', '')}" for m in modules]
        )

        # 🔍 页面列表
        page_summary = "\n".join([f"- {p}" for p in pages]) if pages else "（未定义页面）"

        # ------------------------
        # 🧠 Prompt 构建
        # ------------------------
        prompt = f"""
你是一名经验丰富的前端架构工程师，请根据以下系统 meta 信息，
生成完整的语义化 HTML5 骨架文件，用于多页面或单页应用的结构留白设计。

【系统名称】
{app_name}

【系统描述】
{desc}

【模块信息】
{module_summary}

【前端组件】
{json.dumps(components, ensure_ascii=False, indent=2)}

【约束条件】
{json.dumps(constraints, ensure_ascii=False, indent=2)}

【设计目标】
1. 输出纯 HTML5 文档（<!DOCTYPE html> 开头，含 <head> 与 <body>）。
2. 每个页面或模块应对应一个 <section> 或 <div class="page"> 块。
3. 每个模块需具备语义化区域（如 header、main、footer、aside）。
4. 每个交互元素（按钮、输入框、表格等）必须有唯一 id 和 data-role 属性。
5. 引用外部资源：
   <link rel="stylesheet" href="style.css" />
   <script src="app.js"></script>
6. 不得包含任何 JS 逻辑、解释性文字、Markdown 或注释。
7. 若 meta 中有 database 或 backend 信息，请保留数据展示/录入留白（如表格或表单）。

"""

        return self.chat(prompt)
