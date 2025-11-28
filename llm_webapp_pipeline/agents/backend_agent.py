from pathlib import Path
import json

class BackendAgent:
    """
    后端生成（占位版）：若被 Planner 选中则输出占位 API 结构说明。
    你可以替换为真实代码生成逻辑。
    """
    def generate(self, plan: dict):
        meta_path = plan.get("meta_path", "outputs/meta.json")
        out_dir = Path("outputs/backend")
        out_dir.mkdir(parents=True, exist_ok=True)

        readme = out_dir / "README_backend.txt"
        readme.write_text(
            "占位后端：请在此处接入真实后端代码生成逻辑（如 FastAPI/Flask/Express）。\n"
            f"参考需求：{meta_path}\n",
            encoding="utf-8"
        )
        print("🧱 BackendAgent: 输出占位文件 → outputs/backend/")
        return {"status": "ok", "dir": str(out_dir)}
