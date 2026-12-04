"""Strict JSON reading and writing without nonstandard numeric literals."""

import json
import math
from pathlib import Path


def _reject_constant(value):
    raise ValueError(f"Недопустимая JSON константа: {value}")


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"Число вне допустимого диапазона: {value}")
    return parsed


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Повторяющийся ключ JSON: {key}")
        result[key] = value
    return result


def load_json(filepath):
    with Path(filepath).open(encoding="utf-8") as stream:
        return json.load(
            stream, parse_constant=_reject_constant, parse_float=_finite_float,
            object_pairs_hook=_unique_object,
        )


def save_json(data, filepath):
    encoded = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(encoded, encoding="utf-8")


def ensure_directory(directory):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path
