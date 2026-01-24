def parse_paragraph(para):
    """Возвращает стиль и текст параграфа."""
    style = para.style.name
    text = para.text
    return style, text


def get_level_heading(para):
    """Возвращает уровень заголовка."""
    return int(para.style.name.split()[-1])


def simplify_tree(node):
    """Если у узла нет подзаголовков — оставляем только текст."""
    if not isinstance(node, dict):
        return node

    text = node.get("_text", "")
    children = {k: simplify_tree(v) for k, v in node.items() if k != "_text"}

    if children:
        if text:
            children["_text"] = text
        return children

    return text


def _add_runs_from_md(paragraph, text, underline=False):
    """Добавляет runs в paragraph из простого Markdown."""
    import re

    if not text:
        return

    pattern = re.compile(r"(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*.*?\*)")
    pos = 0
    for match in pattern.finditer(text):
        if match.start() > pos:
            run = paragraph.add_run(text[pos:match.start()])
            if underline:
                run.underline = True

        token = match.group(0)
        content = token.strip("*")
        run = paragraph.add_run(content)
        if token.startswith("***"):
            run.bold = True
            run.italic = True
        elif token.startswith("**"):
            run.bold = True
        else:
            run.italic = True
        if underline:
            run.underline = True

        pos = match.end()

    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        if underline:
            run.underline = True


def add_md_paragraph(doc, text):
    """Добавляет параграф в doc, парся **жирный**, *курсив* и <u>подчерк</u>."""
    import re

    paragraph = doc.add_paragraph()
    if not text:
        return paragraph

    underline_pattern = re.compile(r"<u>(.*?)</u>")
    pos = 0
    for match in underline_pattern.finditer(text):
        if match.start() > pos:
            _add_runs_from_md(paragraph, text[pos:match.start()])

        _add_runs_from_md(paragraph, match.group(1), underline=True)
        pos = match.end()

    if pos < len(text):
        _add_runs_from_md(paragraph, text[pos:])

    return paragraph


def save_docx_from_json(input_json_path, output_docx_path):
    """Создает .docx из JSON-дерева для визуальной проверки."""
    import json
    from docx import Document

    with open(input_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    doc = Document()

    def write_node(node, level):
        if isinstance(node, str):
            for line in node.split("\n"):
                add_md_paragraph(doc, line)
            return

        if not isinstance(node, dict):
            return

        text = node.get("_text", "")
        if text:
            for line in text.split("\n"):
                add_md_paragraph(doc, line)

        for key, value in node.items():
            if key == "_text":
                continue
            doc.add_heading(key, level=min(level, 9))
            write_node(value, level + 1)

    write_node(data, 1)
    output_docx_path.parent.mkdir(exist_ok=True)
    doc.save(output_docx_path)
