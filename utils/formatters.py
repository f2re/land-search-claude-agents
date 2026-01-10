#!/usr/bin/env python3
"""
Форматтеры для вывода данных
"""

from typing import Dict, Any
from datetime import datetime


def format_currency(amount: float, currency: str = "RUB") -> str:
    """
    Форматирование суммы
    """
    if currency == "RUB":
        return f"{amount:,.2f} ₽".replace(',', ' ')
    return f"{amount:,.2f} {currency}"


def format_area(area: float, unit: str = "соток") -> str:
    """
    Форматирование площади
    """
    return f"{area} {unit}"


def format_date(date_str: str) -> str:
    """
    Форматирование даты
    """
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%d.%m.%Y %H:%M')
    except:
        return date_str


def format_report(data: Dict[str, Any]) -> str:
    """
    Форматирование итогового отчета
    """
    report_lines = []
    report_lines.append("="*60)
    report_lines.append("📊 ИТОГОВЫЙ ОТЧЕТ")
    report_lines.append("="*60)
    
    if 'final_report' in data:
        final_report = data['final_report']
        report_lines.append(f"\n✅ Статус: {data.get('status', 'unknown')}")
        report_lines.append(f"📍 Этапов завершено: {final_report.get('stages_completed', 0)}")
        report_lines.append(f"🎯 Успешных этапов: {final_report.get('stages_successful', 0)}")
        report_lines.append(f"📈 Процент успеха: {final_report.get('success_rate', '0%')}")
    
    if 'execution_time_seconds' in data:
        report_lines.append(f"\n⏱️  Время выполнения: {data['execution_time_seconds']:.2f} сек.")
    
    if 'timestamp' in data:
        report_lines.append(f"📅 Время завершения: {format_date(data['timestamp'])}")
    
    report_lines.append("\n" + "="*60)
    
    return "\n".join(report_lines)
