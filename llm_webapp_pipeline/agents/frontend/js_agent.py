from agents.base_agent import BaseAgent
import json

class FrontendJSAgent(BaseAgent):
    """
    通用 JavaScript 生成器：
    - 自动识别 HTML 中所有可交互元素，绑定事件。
    - 生成应用状态初始化与本地存储读写逻辑。
    - 拆分渲染、事件、数据三个功能层级。
    - 使用纯原生 JS，无任何框架依赖。
    """

    def run(self, meta: dict, html_code: str, css_code: str = "") -> str:

      prompt = f"""
你是资深前端工程师。请依据【需求】与【HTML骨架】生成“单文件、纯 JavaScript”脚本，用于浏览器端，无任何框架/打包器。

【需求】
{json.dumps(meta, ensure_ascii=False)}

【HTML骨架（只读，不要复制到输出）】
{html_code[:2000]}

【硬性规则——必须全部满足】
1) 仅输出**纯 JavaScript 源码**，不允许出现：
   - 任意 HTML/DOM 片段（如 <html>、<head>、<body>、<script>、<!DOCTYPE...>）
   - 任意 CSS/样式
   - 任意 Markdown、标题、列表、说明性文字
   - 任意代码围栏（如 ```js / ```）
   - 任意注释（// 或 /* */）
2) 采用 IIFE 与 'use strict'
3) 自动缓存所有带 id 的元素到同名常量；基于 data-role 绑定交互。
4) 本地存储使用 localStorage + JSON.stringify/parse。
5) 必须实现：创建/更新/删除、页面切换（通过 class/样式控制）、renderXxx() 渲染、Blob 导出。
6) 失败容错：若某元素缺失，需空操作防崩溃（存在性判定后再绑定）。
7) 统一以事件委托绑定列表项按钮（减少重复监听）。
8) 不得使用 alert 作为占位；需要 TODO 请以空函数保留。
9) 输出必须以两行边界标记包裹，仅此一次：
   //__JS_BEGIN__
   ...（你的 JS 源码，仅源码）
   //__JS_END__

【注意】仅输出两条边界标记之间的 JS 源码内容，其他任何文字一律不要输出。
"""


      return self.chat(prompt)
