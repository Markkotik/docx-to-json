import json
from pathlib import Path

from docx import Document

from helpers import get_level_heading, parse_paragraph, simplify_tree


def build_tree(doc):
    """Строит дерево без рекурсии: заголовки -> ключи, текст -> значение."""
    result = {}
    stack = [(0, result)]

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue

        style, _ = parse_paragraph(para)
        if style.startswith("Heading"):
            level = get_level_heading(para)
            while stack and stack[-1][0] >= level:
                stack.pop()
            parent = stack[-1][1] if stack else result
            node = {"_text": ""}
            parent[text] = node
            stack.append((level, node))
        else:
            if stack:
                node = stack[-1][1]
                if node["_text"]:
                    node["_text"] += "\n" + text
                else:
                    node["_text"] = text
            else:
                if result.get("_text"):
                    result["_text"] += "\n" + text
                else:
                    result["_text"] = text

    return simplify_tree(result)


def process_file(input_path, output_path):
    doc = Document(input_path)
    result = build_tree(doc)
    output_path.parent.mkdir(exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

