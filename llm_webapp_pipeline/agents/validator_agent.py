import os
import re
import json
from pathlib import Path
from agents.base_agent import BaseAgent

class ValidatorAgent(BaseAgent):
    """
    ✅ 前端验证 Agent：静态检查 + 语义一致性验证
    """

    def validate(self, plan: dict, work_dir: str = "outputs/frontend"):
        print("🧪 ValidatorAgent: 启动两阶段验证")
        work_dir = Path(work_dir)

        html_path = work_dir / "index.html"
        css_path = work_dir / "style.css"
        js_path = work_dir / "app.js"
        meta_path = Path("outputs/meta.json")

        # --- 载入内容 ---
        html = html_path.read_text(encoding="utf-8") if html_path.exists() else ""
        css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""
        js = js_path.read_text(encoding="utf-8") if js_path.exists() else ""
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

        issues = []

        # -----------------------------
        # 阶段一：静态结构验证
        # -----------------------------
        print("🔍 阶段一：静态验证中...")

        if not html or "<html" not in html:
            issues.append("HTML 文件为空或无有效结构")
        if not css.strip():
            issues.append("CSS 文件为空")
        if not js.strip():
            issues.append("JS 文件为空")
        if '<script src="app.js">' not in html:
            issues.append("HTML 未正确引用 app.js")

        if not issues:
            print("✅ 静态结构通过")
        else:
            for i, issue in enumerate(issues, 1):
                print(f"⚠️ [{i}] {issue}")

        # -----------------------------
        # 阶段二：语义一致性验证
        # -----------------------------
        print("🧠 阶段二：语义验证中...")

        semantic_issues = self._semantic_consistency_check(meta, html, js)

        if semantic_issues:
            issues.extend(semantic_issues)
            print(f"⚠️ 检测到 {len(semantic_issues)} 个语义问题")
            for i, issue in enumerate(semantic_issues, 1):
                print(f"   ❌ {issue}")
        else:
            print("✅ 所有功能语义匹配一致")

        # -----------------------------
        # 结果处理
        # -----------------------------
        if issues:
            fixed_dir = self._attempt_fix(meta, html, css, js, work_dir)
            return {"status": "has_issues", "issues": issues, "next_dir": fixed_dir}
        else:
            print("✅ 前端验证完全通过！")
            return {"status": "ok"}

    # -----------------------------
    # 🔍 核心函数：语义一致性检查
    # -----------------------------
    def _semantic_consistency_check(self, meta: dict, html: str, js: str):
        issues = []
        features = meta.get("features", [])
        if not features:
            return issues  # 无 feature 则跳过

        # 提取 JS 函数名
        js_funcs = re.findall(r"function\s+([a-zA-Z0-9_]+)\s*\(", js)
        js_vars = re.findall(r"const\s+([a-zA-Z0-9_]+)\s*=", js)
        js_text = js.lower()

        # HTML 元素 data-role
        html_roles = re.findall(r'data-role="([^"]+)"', html)

        for feature in features:
            f_norm = feature.lower().strip()
            found = False

            # 检查 JS 函数名、变量名、data-role 对应关系
            if any(f_norm in n.lower() for n in js_funcs + js_vars):
                found = True
            elif any(f_norm in r for r in html_roles):
                found = True
            elif f_norm in js_text:
                found = True

            if not found:
                issues.append(f"未检测到与功能 “{feature}” 对应的 JS 或 HTML 实现。")

        # 检查 HTML/JS 是否存在孤立函数或未映射逻辑
        for func in js_funcs:
            if not any(func.lower() in f.lower() for f in features):
                issues.append(f"JS 函数 {func} 未在 meta.features 中定义，可能为多余逻辑。")

        return issues

    # -----------------------------
    # 🛠 调用模型修复（基于 LLM）
    # -----------------------------
    def _attempt_fix(self, meta, html, css, js, base_dir):
        print("⚙️ 调用模型进行自动修复...")
        prompt = f"""
请根据以下 meta.json 的功能需求，对 HTML、CSS、JS 代码进行修复，
确保每个功能都有对应的交互元素和逻辑函数。

【功能需求】
{json.dumps(meta, ensure_ascii=False, indent=2)}

【HTML】
{html[:2000]}

【CSS】
{css[:1500]}

【JS】
{js[:2500]}

【修复要求】
1. 为所有 meta.features 中的功能补全前端逻辑（按钮、事件函数）。
2. 若 HTML 中缺少交互区域，请补充 data-role 元素。
3. 若 JS 中缺少对应函数，请创建空逻辑函数 handleXxx()。
4. 输出 JSON 格式：
{{
  "html_fixed": "<修复后的HTML>",
  "css_fixed": "<修复后的CSS>",
  "js_fixed": "<修复后的JS>"
}}
"""
        try:
            result = self.chat_json(prompt)
            fixed = json.loads(result)
        except Exception as e:
            print(f"⚠️ 修复阶段解析错误: {e}")
            return base_dir

        fixed_dir = Path(f"{base_dir}_fixed")
        fixed_dir.mkdir(parents=True, exist_ok=True)

        (fixed_dir / "index.html").write_text(fixed.get("html_fixed", ""), encoding="utf-8")
        (fixed_dir / "style.css").write_text(fixed.get("css_fixed", ""), encoding="utf-8")
        (fixed_dir / "app.js").write_text(fixed.get("js_fixed", ""), encoding="utf-8")

        print(f"✅ 修复结果已保存到 {fixed_dir}")
        return fixed_dir
