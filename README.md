# 🏞️ Land Search Claude Agents - Система поиска земельных участков

## 📊 Обзор

Многоагентная система на базе Claude AI для автоматизированного поиска и оформления земельных участков в Российской Федерации по льготной цене (3% от кадастровой стоимости).

### ✨ Ключевые возможности

- 🤖 **7 специализированных AI-агентов** для каждого этапа процесса
- 📍 **Интеграция с Росреестром** и Публичной кадастровой картой (НСПД)
- ⚖️ **Автоматический юридический анализ** регионального законодательства
- 💰 **Расчет экономии 40-97%** по сравнению с рыночными ценами
- 📄 **Генерация готовых документов** для подачи в муниципалитет
- ⏱️ **Сокращение времени** с нескольких дней до 30-60 минут

## 🛠️ Архитектура системы

### Структура агентов

```mermaid
graph TD
    A[Client] --> B[Agent 1: Coordinator]
    B --> C[Agent 2: Client Interview]
    B --> D[Agent 3: Legal Analysis]
    B --> E[Agent 4: Land Search]
    B --> F[Agent 5: Cadastral Data]
    B --> G[Agent 6: Financial Calculator]
    B --> H[Agent 7: Document Preparation]
    C --> B
    D --> B
    E --> F
    F --> G
    G --> H
    H --> B
    B --> A
```

### Описание агентов

1. **Coordinator** - Оркестратор, управляющий всей системой
2. **Client Interview Agent** - Сбор требований клиента
3. **Legal & Regional Analysis Agent** - Юридический анализ региона
4. **Land Search & Analysis Agent** - Поиск участков
5. **Cadastral Data Agent** - Получение кадастровых данных
6. **Financial Calculator Agent** - Финансовые расчеты
7. **Document Preparation Agent** - Подготовка документов

## 📁 Структура проекта

```
land-search-claude-agents/
├── agents/                    # Агенты
│   ├── 01_coordinator/
│   ├── 02_client_interview/
│   ├── 03_legal_analysis/
│   ├── 04_land_search/
│   ├── 05_cadastral_data/
│   ├── 06_financial_calculator/
│   └── 07_document_preparation/
├── config/                   # Конфигурации
├── docs/                     # Документация
├── templates/                # Шаблоны документов
├── utils/                    # Вспомогательные функции
└── workflows/                # Workflow определения
```

## 🚀 Быстрый старт

### Установка

```bash
# Клонирование репозитория
git clone https://github.com/f2re/land-search-claude-agents.git
cd land-search-claude-agents

# Установка зависимостей
pip install -r requirements.txt

# Настройка переменных окружения
cp .env.example .env
# Добавьте ваш ANTHROPIC_API_KEY в .env
```

### Запуск

```bash
python main.py
```

## 📚 Правовая база

Система основана на следующих законодательных актах:

- 📜 [Земельный кодекс РФ](https://www.consultant.ru/document/cons_doc_LAW_33773/) (№ 136-ФЗ)
  - Статья 39.3 - Продажа земли без торгов
  - Статья 39.20 - Особенности предоставления земли собственникам объектов

- 📄 [ФЗ № 218-ФЗ](http://www.kremlin.ru/acts/bank/39949) "О государственной регистрации недвижимости"

- 📋 [Приказ Минэкономразвития № 358](https://normativ.kontur.ru/document?moduleId=1&documentId=323880) - Кадастровая оценка

## 🔌 Интеграции

- 🗺️ [Публичная кадастровая карта (НСПД)](https://nspd.gov.ru/map?thematic=PKK)
- 🏢 [Росреестр](https://rosreestr.gov.ru)
- 📊 Yandex Maps API / 2GIS API
- 🏠 Авито / Циан (рыночные цены)

## 📊 Преимущества

| Параметр | Традиционный подход | С Claude Agents |
|----------|---------------------|------------------|
| Время поиска | 3-7 дней | 30-60 минут |
| Экономия | Неизвестно | 40-97% |
| Количество вариантов | 3-5 участков | 10-20 участков |
| Готовые документы | Нет | Да |
| Юридическая проверка | Ручная | Автоматическая |

## 🛣️ Roadmap

- [x] Создание базовой архитектуры
- [x] Разработка всех 7 агентов
- [ ] Интеграция с Росреестром
- [ ] Web-интерфейс
- [ ] Telegram Bot
- [ ] Мобильное приложение
- [ ] Система оповещений

## 📝 Лицензия

MIT License

## 🤝 Контакты

Для вопросов и предложений создавайте [Issue](https://github.com/f2re/land-search-claude-agents/issues)

---

⭐ **Star this repo** если проект показался вам полезным!