from agents.base_agent import BaseAgent

class FrontendCSSAgent(BaseAgent):
    """
    通用视觉样式生成器
    """
    def run(self, meta: dict, html_code: str) -> str:
        prompt = f"""
你是一名 Web 视觉设计专家，请根据以下 HTML 结构生成现代化、通用的 CSS 样式。

【目标】
1. 提供通用风格，不依赖具体应用场景。
2. 采用柔和色系与简洁布局。
3. 支持 hover/active 状态与响应式布局（宽度 < 600px 时堆叠）。
4. 使用 CSS 变量（--bg, --accent, --text）定义主题。
5. 为按钮、输入框、区域容器提供统一风格。
6. 不输出解释、注释或 Markdown，仅输出 CSS。

【HTML结构参考】
{html_code[:2000]}
        """
        return self.chat(prompt)
