#!/usr/bin/env python3
"""
Улучшенный оркестратор с реальной интеграцией Claude API
"""

import json
import asyncio
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging
from datetime import datetime
from anthropic import Anthropic
from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """Оркестратор для управления агентами с интеграцией Claude"""
    
    def __init__(self, config_path: str = "config/agents_config.json"):
        # Загрузка конфигурации
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.agents = self.config['agents']
        self.workflow = self.config['workflow']['stages']
        self.results = {}
        
        # Инициализация Claude API
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY не найден в переменных окружения")
        
        self.client = Anthropic(api_key=api_key)
        logger.info("✅ Claude API клиент инициализирован")
        
        # Создание директории для выходных данных
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    async def call_claude(self, 
                         prompt: str, 
                         system_prompt: str,
                         input_data: Dict[str, Any],
                         agent_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Вызов Claude API
        """
        try:
            # Формирование сообщения пользователя
            user_message = f"{prompt}\n\n## Входные данные\n```json\n{json.dumps(input_data, indent=2, ensure_ascii=False)}\n```"
            
            # Вызов Claude API
            message = self.client.messages.create(
                model=agent_config.get('model', 'claude-3-5-sonnet-20241022'),
                max_tokens=agent_config.get('max_tokens', 4096),
                temperature=agent_config.get('temperature', 0.5),
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )
            
            # Извлечение ответа
            response_text = message.content[0].text
            
            # Попытка парсинга JSON из ответа
            try:
                # Поиск JSON блока в ответе
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    json_text = response_text[json_start:json_end].strip()
                    output = json.loads(json_text)
                elif "{" in response_text and "}" in response_text:
                    # Попытка найти первый JSON объект
                    start = response_text.find("{")
                    end = response_text.rfind("}") + 1
                    json_text = response_text[start:end]
                    output = json.loads(json_text)
                else:
                    output = {"response": response_text}
            except json.JSONDecodeError:
                output = {"response": response_text}
            
            return {
                "status": "success",
                "output": output,
                "raw_response": response_text,
                "usage": {
                    "input_tokens": message.usage.input_tokens,
                    "output_tokens": message.usage.output_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Ошибка вызова Claude API: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "output": {}
            }
    
    async def run_agent(self, agent_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Запуск одного агента
        """
        agent_config = self.agents[agent_id]
        logger.info(f"\n🤖 Запуск агента: {agent_config['name']}")
        logger.info(f"   Роль: {agent_config['role']}")
        logger.info(f"   Модель: {agent_config['model']}")
        
        try:
            # Загрузка промпта
            prompt_path = Path(agent_config['prompt_path'])
            with open(prompt_path, 'r', encoding='utf-8') as f:
                prompt_content = f.read()
            
            # Системный промпт для Claude
            system_prompt = f"""Ты - {agent_config['name']} в системе поиска земельных участков.
Твоя роль: {agent_config['role']}

Отвечай всегда в формате JSON с четкой структурой данных."""
            
            # Вызов Claude
            result = await self.call_claude(
                prompt=prompt_content,
                system_prompt=system_prompt,
                input_data=input_data,
                agent_config=agent_config
            )
            
            # Добавление метаданных
            result.update({
                "agent_id": agent_id,
                "agent_name": agent_config['name'],
                "timestamp": datetime.now().isoformat()
            })
            
            # Сохранение результата агента
            self._save_agent_result(agent_id, result)
            
            logger.info(f"✅ Агент {agent_config['name']} завершил работу")
            if result.get('usage'):
                logger.info(f"   Токенов использовано: {result['usage']['input_tokens']} вход / {result['usage']['output_tokens']} выход")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Ошибка агента {agent_config['name']}: {str(e)}")
            return {
                "agent_id": agent_id,
                "agent_name": agent_config['name'],
                "status": "error",
                "error": str(e),
                "output": {},
                "timestamp": datetime.now().isoformat()
            }
    
    def _save_agent_result(self, agent_id: str, result: Dict[str, Any]):
        """Сохранение результата работы агента"""
        agent_output_dir = self.output_dir / agent_id
        agent_output_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = agent_output_dir / f"result_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        logger.info(f"   💾 Результат сохранен: {filename}")
    
    async def run_stage(self, stage: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Запуск этапа работы
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"📍 ЭТАП: {stage['name'].upper()}")
        logger.info(f"{'='*60}")
        
        if stage['parallel']:
            # Параллельный запуск агентов
            logger.info("⚡ Параллельное выполнение агентов")
            tasks = [self.run_agent(agent_id, context) for agent_id in stage['agents']]
            results = await asyncio.gather(*tasks)
        else:
            # Последовательный запуск агентов
            logger.info("🔄 Последовательное выполнение агентов")
            results = []
            for agent_id in stage['agents']:
                result = await self.run_agent(agent_id, context)
                results.append(result)
                # Обновление контекста результатами агента
                if result.get('output'):
                    context.update(result['output'])
        
        return {
            "stage": stage['name'],
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    async def execute_workflow(self, client_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполнение полного рабочего процесса
        """
        logger.info("\n🚀 Начало выполнения рабочего процесса")
        start_time = datetime.now()
        
        context = {"client_request": client_request}
        workflow_results = []
        
        try:
            # Выполнение только первых двух этапов для MVP
            # initialization и legal_analysis
            mvp_stages = self.workflow[:2]  # Только initialization и legal_analysis
            
            for stage in mvp_stages:
                # Проверка зависимостей
                if 'depends_on' in stage:
                    logger.info(f"   Зависит от: {', '.join(stage['depends_on'])}")
                
                stage_result = await self.run_stage(stage, context)
                workflow_results.append(stage_result)
                
                # Обновление контекста результатами этапа
                for result in stage_result['results']:
                    if result.get('output'):
                        context.update(result['output'])
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info(f"\n✅ Рабочий процесс завершен успешно")
            logger.info(f"⏱️  Время выполнения: {duration:.2f} секунд")
            
            final_result = {
                "status": "success",
                "workflow_results": workflow_results,
                "final_report": self._compile_final_report(workflow_results),
                "execution_time_seconds": duration,
                "timestamp": end_time.isoformat()
            }
            
            return final_result
            
        except Exception as e:
            logger.error(f"❌ Критическая ошибка в рабочем процессе: {str(e)}", exc_info=True)
            return {
                "status": "error",
                "error": str(e),
                "workflow_results": workflow_results,
                "timestamp": datetime.now().isoformat()
            }
    
    def _compile_final_report(self, workflow_results: List[Dict]) -> Dict[str, Any]:
        """
        Составление итогового отчета
        """
        total_stages = len(workflow_results)
        successful_stages = sum(
            1 for stage in workflow_results 
            if all(r.get('status') == 'success' for r in stage.get('results', []))
        )
        
        return {
            "summary": "MVP рабочий процесс выполнен",
            "stages_completed": total_stages,
            "stages_successful": successful_stages,
            "success_rate": f"{(successful_stages/total_stages*100):.1f}%" if total_stages > 0 else "0%",
            "details": workflow_results
        }
