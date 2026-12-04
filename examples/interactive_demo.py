#!/usr/bin/env python3
"""Collect a minimal request and display an offline plan, without saving PII."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from orchestrator import WorkflowPlanner
from utils import format_report


def main():
    print("Локальный план поиска земли. Внешние сервисы и модели не вызываются.")
    try:
        request = {
            "purpose": input("Цель (ИЖС / ЛПХ / Садоводство): ").strip(),
            "region": {"subject": input("Субъект РФ: ").strip()},
            "area": {
                "min": float(input("Минимальная площадь, соток: ")),
                "max": float(input("Максимальная площадь, соток: ")),
                "unit": "соток",
            },
            "budget": {
                "max": float(input("Бюджет приобретения, руб.: ")),
                "currency": "RUB",
                "scope": "acquisition_only",
            },
            "benefits": [],
            "procedure": {"status": "unverified", "route": None},
            "purchase_rate_percent": None,
        }
        print(format_report(WorkflowPlanner().build_plan(request)))
        return 0
    except (ValueError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("Ввод отменён.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
