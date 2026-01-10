#!/usr/bin/env python3
"""
Точка входа для системы поиска земельных участков
"""

import asyncio
import json
import logging
from pathlib import Path
from datetime import datetime
from orchestrator.agent_system import AgentOrchestrator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def save_results(results: dict, output_dir: str = "output"):
    """Сохранение результатов в файл"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_path / f"search_results_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(results, indent=2, ensure_ascii=False, fp=f)
    
    logger.info(f"Результаты сохранены в: {filename}")
    return str(filename)


async def main():
    """
    Главная функция запуска системы
    """
    logger.info("="*60)
    logger.info("🏞️  Land Search Claude Agents - Система поиска земельных участков")
    logger.info("="*60)
    
    try:
        # Инициализация оркестратора
        orchestrator = AgentOrchestrator()
        
        # Пример запроса клиента
        client_request = {
            "purpose": "ИЖС",
            "region": {
                "subject": "Московская область",
                "district": "Истринский"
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
                "city_distance_km": 50,
                "road_access": True
            },
            "utilities": ["электричество", "вода"],
            "benefits": ["многодетная_семья"],
            "timeline": "2026-Q2"
        }
        
        logger.info("\n📋 Запрос клиента:")
        logger.info(json.dumps(client_request, indent=2, ensure_ascii=False))
        
        # Запуск рабочего процесса
        logger.info("\n🚀 Запуск рабочего процесса...\n")
        result = await orchestrator.execute_workflow(client_request)
        
        # Сохранение результатов
        output_file = save_results(result)
        
        # Вывод итогов
        logger.info("\n" + "="*60)
        logger.info("✅ Рабочий процесс завершен успешно!")
        logger.info(f"📊 Результаты сохранены в: {output_file}")
        logger.info("="*60)
        
        # Вывод краткой информации
        if result.get('status') == 'success':
            logger.info("\n📈 Итоговая статистика:")
            final_report = result.get('final_report', {})
            logger.info(f"  - Этапов завершено: {final_report.get('stages_completed', 0)}")
            logger.info(f"  - Статус: {result.get('status')}")
        
    except Exception as e:
        logger.error(f"❌ Ошибка выполнения: {str(e)}", exc_info=True)
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
