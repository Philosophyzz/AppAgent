from pathlib import Path
import json
from agents.frontend.html_agent import FrontendHTMLAgent
from agents.frontend.css_agent import FrontendCSSAgent
from agents.frontend.js_agent import FrontendJSAgent
from utils.sanitizer import sanitize_js

def _load_meta_from_disk() -> dict:
    p = Path("outputs/meta.json")
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}

class FrontendAgent:
    """
    前端三子 Agent 的统一入口（保持类名供 AgentManager 调用）
    """
    def generate(self, plan: dict):
        meta = _load_meta_from_disk()
        out_dir = Path("outputs/frontend")
        out_dir.mkdir(parents=True, exist_ok=True)

        print("🎨 FrontendAgent: 启动三阶段生成")

        # 1) HTML
        html = FrontendHTMLAgent().run(meta, plan)
        (out_dir / "index.html").write_text(html, encoding="utf-8")
        print("html生成完毕")
        # 2) CSS
        css = FrontendCSSAgent().run(meta, html)
        (out_dir / "style.css").write_text(css, encoding="utf-8")
        print("css生成完毕")
        # 3) JS（参考 HTML + CSS）
        raw_js = FrontendJSAgent().run(meta, html, css)
        pure_js = sanitize_js(raw_js)
        (out_dir / "app.js").write_text(pure_js, encoding="utf-8")
        print("js生成完毕")
        print("✅ 前端代码生成完毕 → outputs/frontend/")
        return {"status": "ok", "dir": str(out_dir)}
