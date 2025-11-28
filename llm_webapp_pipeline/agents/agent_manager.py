import importlib
import json
import traceback
from pathlib import Path

class AgentManager:
    def __init__(self):
        # 映射：类名 → 模块路径（类名必须与模块中的类一致）
        self.available_agents = {
            "FrontendAgent": "agents.frontend_pipeline",
            "BackendAgent":  "agents.backend_agent",     # 提供可选后端生成（占位/可实现）
            "DatabaseAgent": "agents.database_agent",    # 提供可选数据库生成（占位/可实现）
            "ValidatorAgent":"agents.validator_agent",
            "TestGenAgent":  "agents.testgen_agent",
        }
        self.log_dir = Path("outputs/logs")
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def run_plan(self, plan_path: str):
        p = Path(plan_path)
        if not p.exists():
            print(f"⚠️ 未找到 plan.json: {plan_path}")
            return
        try:
            plan = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"❌ 解析 plan.json 失败: {e}")
            return

        agents = plan.get("agents_to_run", [])
        if not agents:
            print("⚠️ plan.json 中未定义 agents_to_run")
            return

        for agent_name in agents:
            agent = self._load_agent(agent_name)
            if not agent:
                continue
            print(f"\n🚀 启动 {agent_name} ...")
            try:
                if hasattr(agent, "generate"):
                    result = agent.generate(plan)
                elif hasattr(agent, "run"):
                    result = agent.run(plan)
                elif hasattr(agent, "validate"):
                    result = agent.validate(plan)
                else:
                    print(f"⚠️ {agent_name} 没有可执行方法")
                    continue
                self._save_log(agent_name, result)
            except Exception as e:
                print(f"❌ {agent_name} 执行失败: {e}")
                traceback.print_exc()
                self._save_log(agent_name, str(e), status="error")

    # ---------------- internal ----------------
    def _load_agent(self, name: str):
        module_path = self.available_agents.get(name)
        if not module_path:
            print(f"⚠️ 未知 Agent: {name}")
            return None
        try:
            module = importlib.import_module(module_path)
            cls = getattr(module, name, None)
            if not cls:
                print(f"⚠️ 模块 {module_path} 中未找到类 {name}")
                return None
            return cls()
        except Exception as e:
            print(f"❌ 导入失败 {name}: {e}")
            traceback.print_exc()
            return None

    def _save_log(self, agent_name, result, status="success"):
        logfile = self.log_dir / f"{agent_name.lower()}_{status}.log"
        try:
            if isinstance(result, (dict, list)):
                logfile.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            else:
                logfile.write_text(str(result), encoding="utf-8")
        except Exception:
            pass
