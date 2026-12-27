import json
import re
from typing import Any, Dict, List, Optional, Set, Tuple

# Keys likely relevant to notes, summaries, or text not saved by download.
INTERESTING_KEY = re.compile(
    r"description|summary|note|script|hint|bio|marketing|ai_|transcript|"
    r"instruction|assignment|slide|overview|objective|learning|content|"
    r"message|body|text|caption|title",
    re.IGNORECASE,
)

SKIP_DEEP_PATHS = frozenset(
    {"possible_answers", "feedbacks", "solution", "sample_code", "pre_exercise_code", "sct"}
)


def _truncate(value: Any, max_len: int = 240) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False)
    else:
        text = str(value)
    text = " ".join(text.split())
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def _walk_keys(obj: Any, prefix: str = "") -> List[Tuple[str, Any]]:
    """Flatten nested dicts into dotted paths with leaf values."""
    out: List[Tuple[str, Any]] = []
    if isinstance(obj, dict):
        for key, val in obj.items():
            path = f"{prefix}.{key}" if prefix else key
            if isinstance(val, dict) and val:
                out.extend(_walk_keys(val, path))
            elif isinstance(val, list) and val and isinstance(val[0], dict):
                out.append((path, f"[{len(val)} items]"))
                for i, item in enumerate(val[:3]):
                    out.extend(_walk_keys(item, f"{path}[{i}]"))
                if len(val) > 3:
                    out.append((f"{path}[...]", f"+{len(val) - 3} more"))
            else:
                out.append((path, val))
    return out


def matching_paths(paths: List[Tuple[str, Any]]) -> List[Tuple[str, Any]]:
    return [(p, v) for p, v in paths if INTERESTING_KEY.search(p)]


def all_key_names(obj: Any, prefix: str = "") -> Set[str]:
    names: Set[str] = set()
    if isinstance(obj, dict):
        for key, val in obj.items():
            path = f"{prefix}.{key}" if prefix else key
            names.add(path)
            names |= all_key_names(val, path)
    elif isinstance(obj, list) and obj and isinstance(obj[0], dict):
        for i, item in enumerate(obj[:5]):
            names |= all_key_names(item, f"{prefix}[{i}]")
    return names


def format_inspect_report(
    course_id: int,
    course: Dict[str, Any],
    *,
    samples: Optional[Dict[str, Any]] = None,
    show_all_keys: bool = False,
) -> str:
    lines: List[str] = []
    title = course.get("title") or course.get("name") or "(no title)"
    lines.append(f"Course {course_id}: {title}")
    lines.append("=" * 72)

    top_paths = _walk_keys(course)
    interesting = matching_paths(top_paths)

    lines.append("\n## Interesting fields (notes / descriptions / scripts / AI)")
    if interesting:
        for path, val in sorted(interesting, key=lambda x: x[0].lower()):
            if val in ("", None, [], {}):
                continue
            lines.append(f"\n  {path}")
            lines.append(f"    {_truncate(val)}")
    else:
        lines.append("  (none matched — try --all-keys)")

    chapters = course.get("chapters") or []
    if chapters:
        lines.append(f"\n## Chapters ({len(chapters)})")
        for ch in chapters:
            num = ch.get("number", "?")
            ch_title = ch.get("title") or ch.get("title_meta") or ""
            lines.append(f"\n  Chapter {num}: {ch_title} (id={ch.get('id')})")
            ch_paths = matching_paths(_walk_keys(ch))
            for path, val in ch_paths:
                if val in ("", None, [], {}):
                    continue
                short = path.split(".", 1)[-1] if "." in path else path
                lines.append(f"    {short}: {_truncate(val, 160)}")

    if samples:
        lines.append("\n## Sample exercise / video payloads (first item per chapter)")
        for label, payload in samples.items():
            lines.append(f"\n  --- {label} ---")
            if payload is None:
                lines.append("    (unavailable)")
                continue
            for path, val in sorted(matching_paths(_walk_keys(payload)), key=lambda x: x[0].lower()):
                if any(skip in path for skip in SKIP_DEEP_PATHS):
                    continue
                if val in ("", None, [], {}):
                    continue
                lines.append(f"    {path}: {_truncate(val, 160)}")

    if show_all_keys:
        lines.append("\n## All API keys (dotted paths)")
        for name in sorted(all_key_names(course)):
            lines.append(f"  {name}")
        if samples:
            for label, payload in samples.items():
                if payload:
                    lines.append(f"\n  [{label}]")
                    for name in sorted(all_key_names(payload))[:80]:
                        lines.append(f"    {name}")

    lines.append("\n## Downloaded today by datacamp download")
    lines.append(
        "  datasets, chapter slides_link, exercise .md, video mp4/audio/script/subtitles"
    )
    lines.append(
        "  NOT saved by default: course/chapter descriptions, slide_deck scripts, "
        "instructors, projects, profile extras"
    )
    return "\n".join(lines)
