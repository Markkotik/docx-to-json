import json
from pathlib import Path

from docx import Document

from helpers import get_level_heading, parse_paragraph, simplify_tree


def _get_flag(run, para, attr):
    value = getattr(run, attr, None)
    if value is not None:
        return bool(value)

    run_style = getattr(run, "style", None)
    value = getattr(getattr(run_style, "font", None), attr, None)
    if value is not None:
        return bool(value)

    para_style = getattr(para, "style", None)
    value = getattr(getattr(para_style, "font", None), attr, None)
    return bool(value)


def run_to_md(run, para):
    """Преобразует run в Markdown, сохраняя жирный/курсив/подчерк."""
    text = run.text
    if not text:
        return ""

    is_bold = _get_flag(run, para, "bold")
    is_italic = _get_flag(run, para, "italic")

    if is_bold and is_italic:
        text = f"***{text}***"
    elif is_bold:
        text = f"**{text}**"
    elif is_italic:
        text = f"*{text}*"

    if _get_flag(run, para, "underline"):
        text = f"<u>{text}</u>"

    return text


def paragraph_to_md(para):
    """Собирает Markdown-текст из runs параграфа."""
    return "".join(run_to_md(run, para) for run in para.runs)


def build_tree(doc):
    """Строит дерево без рекурсии: заголовки -> ключи, текст -> значение."""
    result = {}
    stack = [(0, result)]

    for para in doc.paragraphs:
        md_text = paragraph_to_md(para).strip()
        if not md_text:
            continue

        style, _ = parse_paragraph(para)
        if style.startswith("Heading"):
            level = get_level_heading(para)
            while stack and stack[-1][0] >= level:
                stack.pop()
            parent = stack[-1][1] if stack else result
            node = {"_text": ""}
            parent[para.text.strip()] = node
            stack.append((level, node))
        else:
            if stack:
                node = stack[-1][1]
                if node["_text"]:
                    node["_text"] += "\n" + md_text
                else:
                    node["_text"] = md_text
            else:
                if result.get("_text"):
                    result["_text"] += "\n" + md_text
                else:
                    result["_text"] = md_text

    return simplify_tree(result)


def process_file(input_path, output_path):
    doc = Document(input_path)
    result = build_tree(doc)
    output_path.parent.mkdir(exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

