#!/usr/bin/env python3
"""Offline validation and planning. This CLI does not execute agents or search land."""

import argparse
import json
import sys
from pathlib import Path

from orchestrator import WorkflowPlanner
from utils.file_utils import load_json, save_json
from utils.validators import validate_client_request


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Проверка запроса и локальный план. Поиск и юридическая проверка выполняются отдельно в агентской среде."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("validate", "Проверить структуру входного JSON"),
        ("plan", "Сформировать план без выполнения агентов и внешних запросов"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--request", required=True, type=Path, help="Путь к JSON запросу")
        if name == "plan":
            command.add_argument("--output", type=Path, help="Сохранить JSON; по умолчанию вывести в stdout")
    args = parser.parse_args(argv)
    try:
        request = load_json(args.request)
        valid, error = validate_client_request(request)
        if not valid:
            raise ValueError(error)
        if args.command == "validate":
            result = {
                "status": "valid",
                "validation": "structure_only",
                "message": "Структура корректна. Факты, права, льготы и сведения об участках не проверялись.",
            }
        else:
            result = WorkflowPlanner().build_plan(request)
            if args.output:
                if (
                    args.output.resolve() == args.request.resolve()
                    or (args.output.exists() and args.output.samefile(args.request))
                ):
                    raise ValueError("Файл плана не должен совпадать с исходным запросом")
                save_json(result, args.output)
                print(f"План сохранён: {args.output}. Агенты и поиск не запускались.", file=sys.stderr)
                return 0
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
