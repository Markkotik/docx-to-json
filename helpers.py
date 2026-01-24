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

