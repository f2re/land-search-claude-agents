#!/usr/bin/env python3
"""
Интерактивная демонстрация системы
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator import AgentOrchestrator
from utils import validate_client_request


def get_user_input():
    """
    Сбор данных от пользователя
    """
    print("\n" + "="*60)
    print("🏞️  Система поиска земельных участков - Интерактивный режим")
    print("="*60 + "\n")
    
    print("📋 Ответьте на несколько вопросов:\n")
    
    # Цель использования
    print("🎯 Цель использования:")
    print("   1. ИЖС (Индивидуальное жилищное строительство)")
    print("   2. ЛПХ (Личное подсобное хозяйство)")
    print("   3. Садоводство")
    
    purpose_map = {"1": "ИЖС", "2": "ЛПХ", "3": "Садоводство"}
    purpose_choice = input("Введите номер (1-3): ").strip()
    purpose = purpose_map.get(purpose_choice, "ИЖС")
    
    # Регион
    print("\n📍 Регион:")
    region_subject = input("Субъект РФ (например, 'Московская область'): ").strip()
    if not region_subject:
        region_subject = "Московская область"
    
    region_district = input("Район/Город (необязательно): ").strip()
    
    # Площадь
    print("\n📏 Площадь участка:")
    area_min = int(input("Минимальная площадь (соток) [10]: ").strip() or "10")
    area_max = int(input("Максимальная площадь (соток) [15]: ").strip() or "15")
    
    # Бюджет
    print("\n💰 Бюджет:")
    budget_max = int(input("Максимальная сумма (рублей) [500000]: ").strip() or "500000")
    
    # Льготы
    print("\n🎁 Льготы:")
    print("   Есть ли у вас льготы? (многодетная семья, ветеран и т.д.)")
    has_benefits = input("   Да/Нет [N]: ").strip().lower()
    benefits = []
    if has_benefits in ['y', 'yes', 'да', 'д']:
        benefit_type = input("   Укажите тип льготы: ").strip()
        if benefit_type:
            benefits.append(benefit_type)
    
    # Создание запроса
    client_request = {
        "purpose": purpose,
        "region": {
            "subject": region_subject,
            "district": region_district
        },
        "area": {
            "min": area_min,
            "max": area_max,
            "unit": "соток"
        },
        "budget": {
            "max": budget_max,
            "currency": "RUB"
        },
        "infrastructure": {
            "city_distance_km": 50,
            "road_access": True
        },
        "utilities": ["электричество"],
        "benefits": benefits,
        "timeline": "2026-Q2"
    }
    
    return client_request


async def main():
    """
    Главная функция
    """
    try:
        # Сбор данных
        client_request = get_user_input()
        
        # Валидация
        is_valid, error = validate_client_request(client_request)
        if not is_valid:
            print(f"\n❌ Ошибка валидации: {error}")
            return 1
        
        print("\n✅ Данные проверены успешно!")
        print("\n🚀 Запуск поиска...\n")
        
        # Запуск оркестратора
        orchestrator = AgentOrchestrator()
        result = await orchestrator.execute_workflow(client_request)
        
        print("\n\n" + "="*60)
        print("✅ Поиск завершен!")
        print("="*60)
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n❌ Прервано пользователем")
        return 1
    except Exception as e:
        print(f"\n❌ Ошибка: {str(e)}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
