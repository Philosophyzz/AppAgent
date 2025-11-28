# utils/pdf_reader.py
import logging
import pdfplumber
import json
from pathlib import Path

# 屏蔽 pdfplumber 内部的冗余日志
logging.getLogger("pdfminer").setLevel(logging.ERROR)

def parse_pdf(pdf_path):
    """
    解析 PDF，返回结构化数据，包括全文纯文本和所有表格。
    """
    result = {
        "raw_text": "",
        "tables": []
    }

    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                result["raw_text"] += f"\n--- Page {i+1} ---\n{text}\n"

            # 提取表格
            tables = page.extract_tables()
            if tables:
                for t in tables:
                    headers = t[0]
                    rows = [dict(zip(headers, row)) for row in t[1:]]
                    result["tables"].append({
                        "page": i + 1,
                        "headers": headers,
                        "rows": rows
                    })

    # 保存为文件，方便调试
    Path("outputs/pdf_parsed.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    return result
