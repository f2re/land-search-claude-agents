"""Structural checks only: validation does not establish rights or eligibility."""

import math
import re
from datetime import date

PURPOSES = ("ИЖС", "ЛПХ", "Садоводство")
AREA_UNITS = ("м²", "кв.м", "соток", "га")
AGENT_STATUSES = ("draft", "needs_verification", "blocked", "ready_for_review")


def _finite_number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def _positive_number(value):
    return _finite_number(value) and value > 0


def _nonempty_text(value):
    return isinstance(value, str) and bool(value.strip())


def _is_json_value(value):
    if value is None or isinstance(value, (str, bool)) or type(value) is int:
        return True
    if type(value) is float:
        return math.isfinite(value)
    if isinstance(value, list):
        return all(_is_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _is_json_value(item) for key, item in value.items())
    return False


def validate_client_request(request):
    if not isinstance(request, dict):
        return False, "Запрос должен быть JSON объектом"
    if not _is_json_value(request):
        return False, "Запрос должен содержать только JSON значения и конечные числа"
    for field in ("purpose", "region", "area", "budget"):
        if field not in request:
            return False, f"Отсутствует обязательное поле: {field}"
    if request["purpose"] not in PURPOSES:
        return False, f"Допустимые цели: {', '.join(PURPOSES)}"
    region = request["region"]
    if not isinstance(region, dict) or not _nonempty_text(region.get("subject")):
        return False, "region.subject должен быть непустой строкой"
    for field in ("municipality", "district", "settlement"):
        if field in region and region[field] is not None and not _nonempty_text(region[field]):
            return False, f"region.{field} должен быть непустой строкой или null"
    area = request["area"]
    if not isinstance(area, dict):
        return False, "area должен быть объектом"
    for field in ("min", "max"):
        if not _positive_number(area.get(field)):
            return False, f"area.{field} должен быть конечным положительным числом"
    if area["min"] > area["max"]:
        return False, "area.min не может быть больше area.max"
    if area.get("unit") not in AREA_UNITS:
        return False, f"Допустимые area.unit: {', '.join(AREA_UNITS)}"
    budget = request["budget"]
    if not isinstance(budget, dict) or not _positive_number(budget.get("max")):
        return False, "budget.max должен быть конечным положительным числом"
    if budget.get("currency") != "RUB":
        return False, "budget.currency должен быть RUB"
    if "scope" in budget and budget["scope"] not in ("total_project", "acquisition_only"):
        return False, "budget.scope: total_project или acquisition_only"
    for field in ("benefits", "utilities"):
        if field in request and (
            not isinstance(request[field], list)
            or any(not _nonempty_text(value) for value in request[field])
        ):
            return False, f"{field} должен быть списком непустых строк"
    if "target_date" in request and request["target_date"] is not None:
        value = request["target_date"]
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            return False, "target_date должен иметь формат YYYY-MM-DD или null"
        try:
            date.fromisoformat(value)
        except ValueError:
            return False, "target_date содержит несуществующую дату"
    if "cadastral_number" in request and request["cadastral_number"] is not None:
        if not validate_cadastral_number(request["cadastral_number"]):
            return False, "Некорректная структура cadastral_number"
    if "purchase_rate_percent" in request and request["purchase_rate_percent"] is not None:
        rate = request["purchase_rate_percent"]
        if not _finite_number(rate) or not 0 <= rate <= 100:
            return False, "purchase_rate_percent должен быть числом 0–100 или null"
    if "procedure" in request:
        procedure = request["procedure"]
        if not isinstance(procedure, dict):
            return False, "procedure должен быть объектом"
        if procedure.get("status") not in ("unverified", "needs_verification", "verified", "blocked"):
            return False, "Некорректный procedure.status"
        if procedure.get("route") is not None and not _nonempty_text(procedure["route"]):
            return False, "procedure.route должен быть непустой строкой или null"
    return True, None


def validate_agent_output(agent_id, output):
    """Check the common handoff envelope, not the truth of the agent's claims."""
    if not isinstance(output, dict):
        return False, f"Результат {agent_id} должен быть объектом"
    if output.get("status") not in AGENT_STATUSES:
        return False, "Нужен status: draft, needs_verification, blocked или ready_for_review"
    for field in ("facts", "sources", "blockers", "next_actions"):
        if not isinstance(output.get(field), list):
            return False, f"{field} должен быть списком"
    return True, None


def validate_cadastral_number(value):
    """Accept common cadastral-number syntax; never imply registry existence."""
    return isinstance(value, str) and bool(
        re.fullmatch(r"[0-9]{2}:[0-9]{2}:[0-9]{6,7}:[0-9]+", value)
    )
