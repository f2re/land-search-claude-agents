#!/usr/bin/env python3
"""
Утилиты для работы с файлами
"""

import json
from pathlib import Path
from typing import Dict, Any


def save_json(data: Dict[str, Any], filepath: str) -> None:
    """
    Сохранение данных в JSON файл
    """
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_json(filepath: str) -> Dict[str, Any]:
    """
    Загрузка данных из JSON файла
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def ensure_directory(directory: str) -> Path:
    """
    Создание директории если она не существует
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path
