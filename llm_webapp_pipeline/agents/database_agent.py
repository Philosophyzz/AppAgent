from pathlib import Path

class DatabaseAgent:
    """
    数据库生成（占位版）：若被 Planner 选中则输出占位结构说明。
    你可以替换为真实 DB 设计/建表逻辑（SQLite/JSON/Prisma 等）。
    """
    def generate(self, plan: dict):
        out_dir = Path("outputs/database")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "README_database.txt").write_text(
            "占位数据库：请在此处接入真实数据库建模与代码生成流程。\n",
            encoding="utf-8"
        )
        print("🗄️ DatabaseAgent: 输出占位文件 → outputs/database/")
        return {"status": "ok", "dir": str(out_dir)}
