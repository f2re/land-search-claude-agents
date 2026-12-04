"""Formatting helpers for local plans and explicit execution states."""

from datetime import datetime


def format_currency(amount, currency="RUB"):
    symbol = "₽" if currency == "RUB" else currency
    return f"{amount:,.2f} {symbol}".replace(",", " ")


def format_area(area, unit="соток"):
    return f"{area} {unit}"


def format_date(date_str):
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00")).isoformat()
    except (ValueError, AttributeError, TypeError):
        return str(date_str)


def format_report(data):
    lines = [f"Статус: {data.get('status', 'unknown')}"]
    if data.get("status") == "planned":
        lines.extend([
            "Подготовлен локальный план. Агенты и поиск не запускались.",
            f"Этапов запланировано: {len(data.get('workflow', []))}",
            "Правовые основания, ставки и участки требуют отдельной проверки.",
        ])
    if data.get("generated_at"):
        lines.append(f"Время формирования: {format_date(data['generated_at'])}")
    return "\n".join(lines)
