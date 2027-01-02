"""Render schema text as readable and safe Python docstrings."""


def render_docstring(text: str, *, indent: str = "") -> str:
    """Render a triple-double-quoted literal without executing schema text."""
    raw = (
        "\\" in text
        and '"""' not in text
        and all(char.isprintable() or char == "\n" for char in text)
        and not text.endswith(("\\", '"'))
    )
    lines: list[str] = []
    for line in text.split("\n"):
        escaped = ""
        consecutive_quotes = 0
        for character in line:
            if raw:
                escaped += character
            elif character == '"':
                consecutive_quotes += 1
                if consecutive_quotes == 3:
                    escaped += '\\"'
                    consecutive_quotes = 0
                else:
                    escaped += character
                continue
            elif character == "\\":
                escaped += "\\\\"
            elif not character.isprintable():
                escaped += repr(character)[1:-1]
            else:
                escaped += character
            consecutive_quotes = 0
        lines.append(escaped)
    prefix = "r" if raw else ""
    if len(lines) == 1:
        if lines[0].endswith('"'):
            return f'{indent}{prefix}"""{lines[0]}\n{indent}"""'
        return f'{indent}{prefix}"""{lines[0]}"""'
    body = "\n".join(f"{indent}{line}" if line else "" for line in lines[1:])
    return f'{indent}{prefix}"""{lines[0]}\n{body}\n{indent}"""'
