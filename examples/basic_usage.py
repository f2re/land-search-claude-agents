#!/usr/bin/env python3
"""
Пример базового использования системы
"""

import sys
import asyncio
from pathlib import Path

# Добавление родительской директории в sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator import AgentOrchestrator
from utils import format_report


async def main():
    """
    Пример запуска системы
    """
    print("🚀 Запуск примера использования...\n")
    
    # Инициализация оркестратора
    orchestrator = AgentOrchestrator()
    
    # Пример 1: Поиск участка для ИЖС
    client_request_1 = {
        "purpose": "ИЖС",
        "region": {
            "subject": "Московская область",
            "district": "Подольский"
        },
        "area": {
            "min": 10,
            "max": 15,
            "unit": "соток"
        },
        "budget": {
            "max": 500000,
            "currency": "RUB"
        },
        "infrastructure": {
            "city_distance_km": 30,
            "road_access": True
        },
        "utilities": ["электричество"],
        "benefits": [],
        "timeline": "2026-Q2"
    }
    
    print("📋 Пример 1: Поиск участка для ИЖС")
    print(f"   Регион: {client_request_1['region']['subject']}")
    print(f"   Площадь: {client_request_1['area']['min']}-{client_request_1['area']['max']} {client_request_1['area']['unit']}")
    print(f"   Бюджет: {client_request_1['budget']['max']:,} {client_request_1['budget']['currency']}\n")
    
    result = await orchestrator.execute_workflow(client_request_1)
    
    print("\n" + format_report(result))
    
    return result


if __name__ == "__main__":
    asyncio.run(main())
