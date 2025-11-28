import re

JS_BEGIN = r"//__JS_BEGIN__"
JS_END   = r"//__JS_END__"

def sanitize_js(raw: str) -> str:
    # 1) 优先截取边界标记间的内容
    m = re.search(JS_BEGIN + r"(.*)" + JS_END, raw, flags=re.S)
    if m:
        code = m.group(1)
    else:
        code = raw

    # 2) 去掉代码围栏
    code = re.sub(r"```[\s\S]*?```", "", code)

    # 3) 如果不小心混入了 <script>，只取其中 JS
    script = re.search(r"<script[^>]*>([\s\S]*?)</script>", code, flags=re.I)
    if script:
        code = script.group(1)

    # 4) 彻底移除任何 HTML 标签与 DOCTYPE
    code = re.sub(r"<!DOCTYPE[\s\S]*?>", "", code, flags=re.I)
    code = re.sub(r"<[/]?(html|head|body|style|link|meta|title|script)[^>]*>", "", code, flags=re.I)

    # 5) 去掉模型解释性中文/英文段落常见前缀（尽量温和，只清理非代码行）
    code_lines = []
    for line in code.splitlines():
        if re.match(r"^\s*(#|//|\*|/[*]|[*]/|说明|注：|注意|功能|实现|步骤|Step|Feature|Explanation|完整代码|功能说明)", line.strip(), flags=re.I):
            continue
        code_lines.append(line)
    code = "\n".join(code_lines).strip()

    return code
