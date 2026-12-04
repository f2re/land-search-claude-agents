#!/usr/bin/env python3
"""Offline checks: configuration, native adapters, JSON and local Markdown links.

External URLs, legal correctness and installed IDE behavior are not tested here.
"""

import json
from pathlib import Path
import re
import sys
import tomllib
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from orchestrator import WorkflowPlanner
from utils.file_utils import load_json
from utils.validators import validate_client_request

ADAPTERS = {
    "land-coordinator": "01_coordinator",
    "land-interview": "02_client_interview",
    "land-legal": "03_legal_analysis",
    "land-search": "04_land_search",
    "land-cadastre": "05_cadastral_data",
    "land-finance": "06_financial_calculator",
    "land-documents": "07_document_preparation",
}


def _metadata_string(raw):
    """Parse the repository's single-line YAML string subset.

    Supported: JSON-compatible double quotes, YAML single quotes with doubled
    apostrophes, or a plain ASCII identifier. Prose must be quoted. Comments,
    block scalars, flow values, tags, aliases and implicit scalar types are not
    part of this project's metadata format.
    """
    if raw.startswith('"'):
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError("Незавершённая или некорректная строка в двойных кавычках") from exc
    elif raw.startswith("'"):
        if not re.fullmatch(r"'(?:[^']|'')*'", raw):
            raise ValueError("Незавершённая или некорректная строка в одинарных кавычках")
        value = raw[1:-1].replace("''", "'")
    elif (
        re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", raw)
        and raw.lower() not in ("true", "false", "null", "yes", "no", "on", "off")
    ):
        value = raw
    else:
        raise ValueError("Строку нужно заключить в кавычки; допустим простой ASCII идентификатор")
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Строковое значение должно быть непустым")
    return value


def frontmatter(path):
    """Read an exact, deliberately small metadata subset without a YAML package."""
    path = Path(path)
    label = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"Нет точного начального разделителя YAML '---': {label}")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError(f"Нет точного закрывающего разделителя YAML '---': {label}") from exc
    fields = {}
    for number, line in enumerate(lines[1:end], start=2):
        if not line.strip():
            continue
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*): +(.+)", line)
        if not match:
            raise ValueError(f"Неподдерживаемая строка метаданных {label}:{number}")
        key, raw = match[1], match[2].strip()
        if key not in ("name", "description", "subagent", "mainAgent"):
            raise ValueError(f"Неизвестное поле метаданных {key}: {label}:{number}")
        if key in fields:
            raise ValueError(f"Повторяющееся поле метаданных {key}: {label}:{number}")
        if key in ("subagent", "mainAgent"):
            if raw not in ("true", "false"):
                raise ValueError(f"Поле {key} требует true или false: {label}:{number}")
            fields[key] = raw == "true"
        else:
            try:
                fields[key] = _metadata_string(raw)
            except ValueError as exc:
                raise ValueError(f"Некорректное поле {key}: {label}:{number}: {exc}") from exc
    if not fields.get("name") or not fields.get("description"):
        raise ValueError(f"Нет name/description: {label}")
    return fields, text


def markdown_links(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"(?ms)^(```|~~~).*?^\1[^\n]*$", "", text)
    for match in re.finditer(r"!?\[[^\]\n]*\]\(([^\s)]+)(?:\s+[^)]*)?\)", text):
        target = match[1].strip("<>")
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        local = (ROOT if parsed.path.startswith("/") else path.parent) / unquote(parsed.path.lstrip("/") if parsed.path.startswith("/") else parsed.path)
        if not local.resolve().is_relative_to(ROOT):
            raise ValueError(f"Ссылка выходит из репозитория: {path.relative_to(ROOT)} → {target}")
        if not local.exists():
            raise ValueError(f"Битая локальная ссылка: {path.relative_to(ROOT)} → {target}")


def main():
    planner = WorkflowPlanner()
    for name, relative in planner.config.get("references", {}).items():
        if not (ROOT / relative).is_file():
            raise ValueError(f"Нет файла references.{name}: {relative}")
    for name in ("execute_agents", "external_requests", "submit_documents"):
        if planner.config.get("settings", {}).get(name) is not False:
            raise ValueError(f"Offline settings.{name} должен быть false")
    for path in sorted(ROOT.rglob("*.json")):
        if ".git" not in path.parts and "output" not in path.relative_to(ROOT).parts:
            load_json(path)
    valid, error = validate_client_request(load_json(ROOT / "examples/client_request_example.json"))
    if not valid:
        raise ValueError(error)
    for name, role in ADAPTERS.items():
        canonical = f"agents/{role}/prompt.md"
        codex_path = ROOT / ".codex/agents" / f"{name}.toml"
        with codex_path.open("rb") as stream:
            codex = tomllib.load(stream)
        for key in ("name", "description", "developer_instructions"):
            if not isinstance(codex.get(key), str) or not codex[key].strip():
                raise ValueError(f"Некорректный {key}: {codex_path.relative_to(ROOT)}")
        if codex["name"] != name or canonical not in codex["developer_instructions"]:
            raise ValueError(f"Адаптер Codex не соответствует роли: {name}")
        for directory in (".agents/agents", ".claude/agents"):
            path = ROOT / directory / f"{name}.md"
            fields, text = frontmatter(path)
            if fields["name"] != name or canonical not in text:
                raise ValueError(f"Адаптер не соответствует роли: {path.relative_to(ROOT)}")
            if directory == ".agents/agents" and (
                fields.get("subagent") is not True or fields.get("mainAgent") is not False
            ):
                raise ValueError(f"Неверный тип агента Antigravity: {name}")
    skill, _ = frontmatter(ROOT / ".agents/skills/land-search/SKILL.md")
    if skill["name"] != "land-search":
        raise ValueError("Неверное имя общего skill")
    for path in sorted(ROOT.rglob("*.md")):
        if not any(part in (".git", "output", ".venv", "venv") for part in path.relative_to(ROOT).parts):
            markdown_links(path)
    print("OK: JSON, конфигурация, 21 адаптер, общий skill и локальные Markdown ссылки.")
    print("Внешние URL, редакции законов и запуск в IDE этой проверкой не подтверждаются.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, TypeError) as exc:
        print(f"Ошибка проверки: {exc}", file=sys.stderr)
        raise SystemExit(1)
