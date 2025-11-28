from .base_agent import BaseAgent
from pathlib import Path
import json, re, os

class ExtractorAgent(BaseAgent):
    """
    🔍 智能需求抽取 Agent
    能提取并扩展需求文档中的功能、架构、API、数据库设计、用户交互等信息。
    具备自我推理和补全能力，确保 meta.json 结构完整且语义一致。
    """

    def run(self, doc_text: str, config: dict = None) -> dict:
        print("🧩 正在抽取并扩展需求信息...")

        config_hint = json.dumps(config or {}, ensure_ascii=False, indent=2)

        prompt = f"""
你是一名资深系统分析师与架构设计专家。
请深度阅读以下自然语言需求文档，从中**提取并扩展**系统的结构化信息。
当文档缺失部分描述时，你必须根据常识和上下文进行合理补全与推理。

【任务目标】
生成一份完整的系统 meta 描述，其中包括但不限于：
1. 功能模块（模块名称、详细描述、典型输入输出示例）
2. 前端结构（页面、组件、关键交互逻辑）
3. 后端结构（主要 API、服务层逻辑、认证方式）
4. 数据库结构（实体、表、字段、关系）
5. 业务逻辑（主要流程、边界条件、异常处理）
6. 技术约束（前后端框架、数据库类型、第三方依赖）
7. 若有模糊或未明确说明的功能，请你根据上下文**合理推测并补全**
8. 若与 config.json 信息冲突，请保留两种可能并注明差异

【输入文档】
{doc_text}

【现有配置（config.json）】
{config_hint}

请输出符合以下结构的 JSON。对于缺失信息，请推断并补全，必要时虚拟合理字段。
严格遵守 JSON 格式，不允许出现解释或 Markdown。

{{
  "app_name": "系统或应用名称",
  "description": "对整个系统的综合说明（可由文档推断补全）",
  "modules": [
    {{
      "name": "模块名",
      "desc": "模块的详细描述",
      "inputs": ["输入字段或用户操作"],
      "outputs": ["输出结果或页面反馈"],
      "extended_logic": "若有复杂逻辑或状态流转，请说明"
    }}
  ],
  "frontend": {{
    "framework": "推断的前端框架（如 React/Vue/原生JS）",
    "pages": ["主要页面"],
    "components": ["关键组件，如表单、列表、图表"],
    "interactions": ["典型交互流程，如搜索、筛选、导出"]
  }},
  "backend": {{
    "required": true,
    "framework": "后端框架（如 Flask/FastAPI/Node）",
    "apis": [
      {{"name": "API 名称", "method": "GET/POST", "path": "/xxx", "desc": "说明"}}
    ],
    "has_auth": true
  }},
  "database": {{
    "required": true,
    "type": "数据库类型（如 MySQL、MongoDB）",
    "tables": [
      {{"name": "表名", "fields": ["字段1", "字段2"], "relations": "一对多/多对多"}}
    ]
  }},
  "constraints": {{
    "frontend": ["样式要求、框架限制"],
    "backend": ["性能、并发、部署限制"],
    "database": ["数据一致性、索引要求"]
  }},
  "dependencies": ["需求文档", "模型推理结果"],
  "inferred_notes": "说明你如何补全和扩展缺失信息"
}}
"""

        response = self.chat_json(prompt)

        os.makedirs("outputs", exist_ok=True)
        Path("outputs/meta_raw.txt").write_text(response, encoding="utf-8")

        # 尝试解析 JSON
        matches = re.findall(r"\{[\s\S]*\}", response)
        for t in matches or [response]:
            try:
                data = json.loads(t)
                Path("outputs/meta.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                print("✅ 成功生成扩展版 meta.json")
                return data
            except json.JSONDecodeError:
                continue

        print("⚠️ JSON 解析失败，已保存原始输出")
        return {"raw_output": response}
