import json
import subprocess
import re
from pathlib import Path
from PyPDF2 import PdfReader
import html

# ==========================================================
# 1️⃣ 读取需求文档 PDF
# ==========================================================
def read_pdf_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return text.strip()

# ==========================================================
# 2️⃣ 构造提示词
# ==========================================================
def build_prompt(requirement_text: str) -> str:
    return f"""
你是一名资深前端全栈工程师，现在要为以下应用需求生成完整前端实现。

【需求文档】
{requirement_text}

【任务目标】
请输出完整的 HTML、CSS、JS 前端实现。应用必须可直接在浏览器中运行。

【输出格式】
请严格输出 JSON：
{{
  "html": "<完整HTML代码>",
  "css": "<完整CSS代码>",
  "js": "<完整JS代码>",
  "analysis": "<你的开发思路>"
}}

【具体要求】
- HTML: 包含完整结构、语义化标签、功能区块（列表区、编辑区、工具栏等）
- CSS: 使用现代布局(Flex/Grid)、全局变量(--bg, --accent)、按钮交互样式
- JS: 纯原生JS，不依赖框架；实现增删改查、导入导出、localStorage保存、搜索过滤、导出PDF。
- 保证三部分代码可直接在浏览器运行。

⚠️ 不要输出 <think>、反引号、markdown 说明文字。
⚠️ JSON 顶层键必须是 html/css/js/analysis。
    """

# ==========================================================
# 3️⃣ 调用本地 LLM (Ollama)
# ==========================================================
def call_local_llm(prompt: str, model: str = "qwen3:8b") -> str:
    cmd = ["ollama", "run", model, "--format", "json"]
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate(input=prompt.encode("utf-8"))
    if stderr:
        print("⚠️ LLM stderr:", stderr.decode("utf-8", errors="ignore"))
    return stdout.decode("utf-8", errors="ignore")

# ==========================================================
# 4️⃣ 尝试解析输出（容错）
# ==========================================================
import json, re, html as html_lib

def parse_llm_output(raw: str):
    """
    智能解析 LLM 输出，移除 <think> / markdown 包裹；
    只做“轻量反转义”，避免破坏 UTF-8 中文。
    """
    # 1) 去掉思考块与markdown代码块包裹
    cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.S)
    cleaned = cleaned.replace("```json", "").replace("```", "")
    cleaned = cleaned.replace("输出如下：", "").replace("以下是结果：", "")
    cleaned = cleaned.strip()

    # 2) 优先解析 JSON（整段）
    data = _try_json(cleaned)
    if not data:
        # 3) 提取第一个 JSON 块再解析
        m = re.search(r"\{[\s\S]*\}", cleaned)
        data = _try_json(m.group(0)) if m else None

    if data and isinstance(data, dict):
        return _normalize_output(data, cleaned)

    # 4) 回退：直接从文本里抓 HTML/CSS/JS 代码块
    html_code = _pick_html(cleaned)
    css_code  = _pick_css(cleaned)
    js_code   = _pick_js(cleaned)
    return {
        "html": _light_unescape(html_code),
        "css":  _light_unescape(css_code),
        "js":   _light_unescape(js_code),
        "analysis": cleaned[:2000]
    }

def _try_json(s: str):
    try:
        return json.loads(s)
    except Exception:
        return None

def _normalize_output(data: dict, fallback_text: str):
    # 兼容大小写/别名键
    html_code = data.get("html") or data.get("HTML") or data.get("htmlCode") or ""
    css_code  = data.get("css")  or data.get("CSS")  or data.get("cssCode")  or ""
    js_code   = data.get("js")   or data.get("JS")   or data.get("javascript") or data.get("jsCode") or ""
    analysis  = data.get("analysis") or ""

    # 仅做“轻量反转义”（\n \t \" \\），不做 unicode_escape！
    html_code = _light_unescape(html_code)
    css_code  = _light_unescape(css_code)
    js_code   = _light_unescape(js_code)
    analysis  = _light_unescape(analysis) or fallback_text[:2000]

    # 强制确保 HTML 里有 UTF-8 meta
    html_code = _ensure_utf8_meta(html_code)

    return {"html": html_code, "css": css_code, "js": js_code, "analysis": analysis}

def _light_unescape(s: str) -> str:
    """轻量反转义：只替换常见转义，不二次解码 UTF-8。"""
    if not isinstance(s, str):
        return ""
    # 只在明显是“文字里的 \\n”时改成真正换行
    if "\\n" in s and "\n" not in s:
        s = s.replace("\\n", "\n")
    if "\\t" in s and "\t" not in s:
        s = s.replace("\\t", "\t")
    s = s.replace("\\r", "")        # 丢掉 \r
    s = s.replace('\\"', '"')       # 还原 \"
    s = s.replace("\\'", "'")       # 还原 \'
    s = s.replace("\\\\", "\\")     # 还原 \\
    # HTML 实体（&lt; &gt; &amp;）做一次解码
    s = html_lib.unescape(s)
    # 收尾清理
    s = re.sub(r"\r+", "", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()

def _ensure_utf8_meta(html_text: str) -> str:
    """保证 HTML 里有 <meta charset="UTF-8">，防止浏览器用GBK渲染。"""
    if not html_text:
        return html_text
    lower = html_text.lower()
    if "<html" in lower and "charset" not in lower:
        # 在 <head> 后面插入
        return re.sub(r"(?i)(<head[^>]*>)", r'\1\n  <meta charset="UTF-8">', html_text, count=1)
    return html_text

def _pick_html(text: str) -> str:
    m = re.search(r"<!doctype html>[\s\S]*?</html>", text, flags=re.I)
    if m: return m.group(0)
    m = re.search(r"<html[\s\S]*?</html>", text, flags=re.I)
    return m.group(0) if m else ""

def _pick_css(text: str) -> str:
    # 取第一个成片的选择器块
    m = re.search(r"(?s)[.#@\w][\s\w\-\:\[\]\(\)#\.]*\{[\s\S]*?\}", text)
    return m.group(0) if m else ""

def _pick_js(text: str) -> str:
    # 取到一个 IIFE 或常见 JS 入口
    m = re.search(r"(?s)\(function\s*\([\s\S]*?\)\s*\{[\s\S]*?\}\)\(\);", text)
    if m: return m.group(0)
    m = re.search(r"(?s)(const|let|var|function|document|window)[\s\S]+", text)
    return m.group(0) if m else ""

# ==========================================================
# 5️⃣ 保存输出
# ==========================================================
def save_outputs(parsed, output_dir="outputs/direct_llm"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    def write_safe(path, content, label):
        if not content.strip():
            print(f"⚠️ {label} 内容为空，可能解析失败")
        path.write_text(content, encoding="utf-8", errors="ignore")

    write_safe(out / "index.html", parsed.get("html", ""), "HTML")
    write_safe(out / "style.css", parsed.get("css", ""), "CSS")
    write_safe(out / "app.js", parsed.get("js", ""), "JS")
    write_safe(out / "analysis.txt", parsed.get("analysis", ""), "分析")

    print(f"✅ 文件已保存至 {out.resolve()}")



# ==========================================================
# 6️⃣ 主流程
# ==========================================================
def main(pdf_path):
    print(f"📄 正在读取需求文档: {pdf_path}")
    requirement = read_pdf_text(pdf_path)
    print(f"📋 文档长度: {len(requirement)} 字符")

    print("🧠 构建 prompt...")
    prompt = build_prompt(requirement)

    print("🚀 调用本地模型 qwen3:8b ...")
    raw_output = call_local_llm(prompt)

    print("📦 解析模型输出...")
    parsed = parse_llm_output(raw_output)

    print("💾 保存生成文件...")
    save_outputs(parsed)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("❌ 用法: python local_llm_direct_test.py 需求文档.pdf")
    else:
        main(sys.argv[1])
