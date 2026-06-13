import re


def sanitize_filename(filename: str) -> str:
    return re.sub(r'[^a-zA-Z0-9.\-_]', '', filename)


def get_file_extension(filename: str) -> str:
    if "." in filename:
        return filename.rsplit(".", 1)[-1].lower()
    return ""


def is_supported_file(filename: str, supported: list) -> bool:
    ext = get_file_extension(filename)
    return ext in supported


def truncate_text(text: str, max_chars: int = 2000) -> str:
    if len(text) > max_chars:
        return text[:max_chars] + "..."
    return text


def format_history(history: list) -> str:
    """Converts list of {role, content} dicts to readable string."""
    if not history:
        return "None"
    lines = []
    for turn in history:
        role = turn.get("role", "unknown").capitalize()
        content = turn.get("content", "")
        lines.append(f"{role}: {content}")
    return "\n".join(lines)
