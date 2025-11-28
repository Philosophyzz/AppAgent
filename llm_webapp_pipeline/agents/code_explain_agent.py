import json
from pathlib import Path
from agents.base_agent import BaseAgent

class CodeExplainAgent(BaseAgent):
    def explain(self, code_dir: str, meta: dict) -> dict:
        html = Path(code_dir, "index.html").read_text(encoding="utf-8") if Path(code_dir, "index.html").exists() else ""
        js   = Path(code_dir, "app.js").read_text(encoding="utf-8") if Path(code_dir, "app.js").exists() else ""

        prompt = f"""
基于 meta.json 与前端代码，输出“代码已实现功能”的结构化 JSON。

【meta.json】
{json.dumps(meta, ensure_ascii=False, indent=2)}

【index.html（截断）】
{html[:4000]}

【app.js（截断）】
{js[:4000]}

输出：
{{
  "app_name": "{meta.get('app_name','WebApp')}",
  "modules": [
    {{
      "name": "<string>",
      "actions": [
        {{ "name": "<string>", "trigger": "<#id 或 [data-role=xxx] >", "effect": "<简述>" }}
      ]
    }}
  ],
  "ui": {{
    "pages": ["<string>"],
    "components": ["<string>"]
  }}
}}
仅输出 JSON。
"""
        text = self.chat(prompt)
        try:
            return json.loads(text)
        except Exception:
            return {"app_name": meta.get("app_name","WebApp"), "modules": [], "ui": {"pages": [], "components": []}}
