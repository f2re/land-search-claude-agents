#!/usr/bin/env python3
"""
Валидаторы для проверки данных
"""

from typing import Dict, Any, List, Optional
import re


def validate_client_request(request: Dict[str, Any]) -> tuple[bool, Optional[str]]:
    """
    Проверка запроса клиента
    
    Returns:
        (valid, error_message)
    """
    required_fields = ['purpose', 'region', 'area', 'budget']
    
    for field in required_fields:
        if field not in request:
            return False, f"Отсутствует обязательное поле: {field}"
    
    # Проверка цели
    valid_purposes = ["ИЖС", "ЛПХ", "Садоводство"]
    if request['purpose'] not in valid_purposes:
        return False, f"Неверная цель. Допустимые значения: {', '.join(valid_purposes)}"
    
    # Проверка региона
    if not isinstance(request['region'], dict):
        return False, "Поле 'region' должно быть словарем"
    
    if 'subject' not in request['region']:
        return False, "Отсутствует субъект РФ в region.subject"
    
    # Проверка площади
    if not isinstance(request['area'], dict):
        return False, "Поле 'area' должно быть словарем"
    
    if 'min' not in request['area'] or 'max' not in request['area']:
        return False, "Отсутствуют area.min или area.max"
    
    if request['area']['min'] > request['area']['max']:
        return False, "area.min не может быть больше area.max"
    
    # Проверка бюджета
    if not isinstance(request['budget'], dict):
        return False, "Поле 'budget' должно быть словарем"
    
    if 'max' not in request['budget']:
        return False, "Отсутствует budget.max"
    
    if request['budget']['max'] <= 0:
        return False, "budget.max должен быть положительным числом"
    
    return True, None


def validate_agent_output(agent_id: str, output: Dict[str, Any]) -> tuple[bool, Optional[str]]:
    """
    Проверка выходных данных агента
    
    Returns:
        (valid, error_message)
    """
    if not output:
        return False, "Пустые выходные данные"
    
    if agent_id == "client_interview":
        required = ['purpose', 'region', 'area', 'budget']
        for field in required:
            if field not in output:
                return False, f"Отсутствует поле: {field}"
    
    elif agent_id == "legal_analysis":
        required = ['region', 'rate', 'summary']
        for field in required:
            if field not in output:
                return False, f"Отсутствует поле: {field}"
        
        if 'percent' not in output.get('rate', {}):
            return False, "Отсутствует rate.percent"
    
    return True, None


def validate_cadastral_number(cadastral_number: str) -> bool:
    """
    Проверка кадастрового номера
    Формат: XX:XX:XXXXXXX:XXXX
    """
    pattern = r'^\d{2}:\d{2}:\d{7}:\d{1,5}$'
    return bool(re.match(pattern, cadastral_number))
