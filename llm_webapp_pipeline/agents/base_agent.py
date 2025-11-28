import requests
import json
import os
import re
import time
from pathlib import Path
import yaml

class BaseAgent:
    """
    通用智能体基类：
    - 调用 Ollama 本地模型 (HTTP)
    - 自动清洗输出 (<think>、解释文本)
    - 自动重试机制
    """

    def __init__(self, config_path="config.yaml"):
        conf = yaml.safe_load(open(config_path, "r", encoding="utf-8"))
        self.host = conf["ollama"]["host"].rstrip("/")
        self.model = conf["ollama"]["model"]
        os.makedirs("outputs", exist_ok=True)
        self.history_dir = Path("outputs/history")
        self.history_dir.mkdir(exist_ok=True)

    # =============================
    # 🔹 核心请求函数
    # =============================
    def _post_generate(self, payload: dict, retries: int = 2) -> str:
        """
        向 Ollama 模型发起请求并流式接收结果
        自动重试 & 清洗
        """
        payload.setdefault("model", self.model)
        payload.setdefault("stream", True)

        chunks_path = Path("outputs/last_ollama_chunks.ndjson")
        buf = []

        for attempt in range(retries):
            try:
                with requests.post(f"{self.host}/api/generate", json=payload, stream=True, timeout=180) as r, \
                        chunks_path.open("w", encoding="utf-8") as f:
                    r.raise_for_status()
                    for line in r.iter_lines():
                        if not line:
                            continue
                        try:
                            line_str = line.decode("utf-8", errors="ignore")
                            f.write(line_str + "\n")
                            obj = json.loads(line_str)
                            if "response" in obj:
                                buf.append(obj["response"])
                            if obj.get("done"):
                                break
                        except Exception as e:
                            print("⚠️ 分片解析错误:", e)
                            continue

                text = "".join(buf).strip()
                text_cleaned = self._clean_output(text)

                # 保存
                Path("outputs/last_response.txt").write_text(text, encoding="utf-8")
                self._save_history(payload.get("prompt", ""), text)

                if text_cleaned:
                    return text_cleaned
                else:
                    print(f"⚠️ 模型输出为空，尝试重试 {attempt+1}/{retries} ...")
                    time.sleep(1)
                    continue

            except Exception as e:
                print(f"❌ 调用模型失败（第 {attempt+1} 次）: {e}")
                time.sleep(2)

        print("⚠️ 模型多次无有效输出，返回空字符串")
        return ""

    # =============================
    # 🔹 清洗输出
    # =============================
    def _clean_output(self, text: str) -> str:
        """
        清理模型输出中的 <think> 思考链与 markdown 代码围栏。
        保守清洗，避免改动 JSON/HTML/CSS/JS 正文内容。
        """
        # 去除 <think>...</think>
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        # 去除 ```xxx 与 ``` 围栏
        text = re.sub(r"```(?:html|css|js|javascript)?", "", text, flags=re.IGNORECASE)
        text = text.replace("```", "")
        # 收尾空白
        return text.strip()


    # =============================
    # 🔹 聊天接口
    # =============================
    def chat(self, prompt: str) -> str:
        return self._post_generate({"prompt": prompt})

    def chat_json(self, prompt: str) -> str:
        """
        按“JSON意图”提示模型，但**返回字符串**，由上层自己做 json.loads。
        这样保持对你既有 Extractor/Planner 的兼容性。
        """
        return self._post_generate({"prompt": prompt, "format": "json"})

    # =============================
    # 🔹 日志存档
    # =============================
    def _save_history(self, prompt: str, output: str):
        ts = time.strftime("%Y%m%d_%H%M%S")
        file = self.history_dir / f"{ts}_{self.model.replace(':','_')}.log"
        with open(file, "w", encoding="utf-8") as f:
            f.write("=== Prompt ===\n")
            f.write(prompt.strip())
            f.write("\n\n=== Output ===\n")
            f.write(output.strip())
