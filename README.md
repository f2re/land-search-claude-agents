# 🏞️ Land Search Claude Agents - Система поиска земельных участков

## 📊 Обзор

Многоагентная система на базе Claude AI для автоматизированного поиска и оформления земельных участков в Российской Федерации по льготной цене (3% от кадастровой стоимости).

## 🎯 Текущий статус: MVP (Минимально Рабочий Продукт)

**✅ Реализовано:**
- ✨ Оркестратор с реальной интеграцией Claude API
- 🤖 Agent 01: Coordinator (Координатор системы)
- 👤 Agent 02: Client Interview (Сбор требований клиента)
- 💾 Сохранение результатов работы каждого агента
- 📝 Логирование всех этапов процесса
- 🔄 Асинхронное выполнение агентов

**🚧 В разработке:**
- Agent 03: Legal Analysis (Юридический анализ)
- Agent 04: Land Search (Поиск участков)
- Agent 05: Cadastral Data (Кадастровые данные)
- Agent 06: Financial Calculator (Финансовые расчеты)
- Agent 07: Document Preparation (Подготовка документов)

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

1. **✅ Coordinator** - Оркестратор, управляющий всей системой
2. **✅ Client Interview Agent** - Сбор требований клиента
3. **🚧 Legal & Regional Analysis Agent** - Юридический анализ региона
4. **🚧 Land Search & Analysis Agent** - Поиск участков
5. **🚧 Cadastral Data Agent** - Получение кадастровых данных
6. **🚧 Financial Calculator Agent** - Финансовые расчеты
7. **🚧 Document Preparation Agent** - Подготовка документов

## 📁 Структура проекта

```
land-search-claude-agents/
├── agents/                    # Агенты
│   ├── 01_coordinator/        # ✅ Координатор
│   ├── 02_client_interview/   # ✅ Интервью клиента
│   ├── 03_legal_analysis/     # 🚧 Юридический анализ
│   ├── 04_land_search/        # 🚧 Поиск участков
│   ├── 05_cadastral_data/     # 🚧 Кадастровые данные
│   ├── 06_financial_calculator/ # 🚧 Финансовые расчеты
│   └── 07_document_preparation/ # 🚧 Подготовка документов
├── config/                   # Конфигурации
│   └── agents_config.json   # Конфигурация агентов
├── orchestrator/             # Оркестратор
│   ├── agent_system.py      # ✅ Реальная интеграция Claude API
│   └── workflow.py          # Определения рабочих процессов
├── output/                   # Выходные данные агентов
├── docs/                     # Документация
├── main.py                   # ✅ Точка входа
├── requirements.txt          # ✅ Зависимости
└── .env.example              # ✅ Пример переменных окружения
```

## 🚀 Быстрый старт

### Требования

- Python 3.8+
- Anthropic API Key (получить на [console.anthropic.com](https://console.anthropic.com))

### Установка

```bash
# Клонирование репозитория
git clone https://github.com/f2re/land-search-claude-agents.git
cd land-search-claude-agents

# Установка зависимостей
pip install -r requirements.txt

# Настройка переменных окружения
cp .env.example .env
# Откройте .env и добавьте ваш ANTHROPIC_API_KEY
```

### Настройка .env файла

Откройте файл `.env` и добавьте ваш API ключ:

```env
ANTHROPIC_API_KEY=sk-ant-api03-ваш-ключ-здесь
```

### Запуск MVP

```bash
python main.py
```

### Ожидаемый результат

После запуска система:
1. 🤖 Инициализирует координатора
2. 👤 Запустит агента интервьюирования клиента
3. 💾 Сохранит результаты в директорию `output/`
4. 📊 Создаст итоговый отчет с временными метками

### Пример вывода

```
============================================================
🏞️  Land Search Claude Agents - Система поиска земельных участков
============================================================

✅ Claude API клиент инициализирован

📋 Запрос клиента:
{
  "purpose": "ИЖС",
  "region": {
    "subject": "Московская область",
    "district": "Истринский"
  },
  ...
}

🚀 Запуск рабочего процесса...

============================================================
📍 ЭТАП: INITIALIZATION
============================================================
🤖 Запуск агента: Coordinator
   Роль: orchestrator
   Модель: claude-3-5-sonnet-20241022
✅ Агент Coordinator завершил работу
   Токенов использовано: 1250 вход / 850 выход
   💾 Результат сохранен: output/coordinator/result_20260110_045600.json

🤖 Запуск агента: Client Interview Agent
   Роль: data_collector
   Модель: claude-3-5-sonnet-20241022
✅ Агент Client Interview Agent завершил работу
   Токенов использовано: 980 вход / 420 выход
   💾 Результат сохранен: output/client_interview/result_20260110_045602.json

✅ Рабочий процесс завершен успешно
⏱️  Время выполнения: 5.34 секунд

============================================================
✅ Рабочий процесс завершен успешно!
📊 Результаты сохранены в: output/search_results_20260110_045602.json
============================================================
```

### Структура выходных данных

Результаты сохраняются в следующей структуре:

```
output/
├── coordinator/
│   └── result_YYYYMMDD_HHMMSS.json
├── client_interview/
│   └── result_YYYYMMDD_HHMMSS.json
└── search_results_YYYYMMDD_HHMMSS.json  # Итоговый отчет
```

## 📚 Правовая база

Система основана на следующих законодательных актах:

- 📜 [Земельный кодекс РФ](https://www.consultant.ru/document/cons_doc_LAW_33773/) (№ 136-ФЗ)
  - Статья 39.3 - Продажа земли без торгов
  - Статья 39.20 - Особенности предоставления земли собственникам объектов

- 📄 [ФЗ № 218-ФЗ](http://www.kremlin.ru/acts/bank/39949) "О государственной регистрации недвижимости"

- 📋 [Приказ Минэкономразвития № 358](https://normativ.kontur.ru/document?moduleId=1&documentId=323880) - Кадастровая оценка

## 🔌 Интеграции

### ✅ Реализовано
- Anthropic Claude API (GPT-4 уровня для агентов)

### 🚧 Планируется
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

### Phase 1: MVP (✅ Завершено)
- [x] Создание базовой архитектуры
- [x] Интеграция с Claude API
- [x] Оркестратор с реальной работой
- [x] Agent 01: Coordinator
- [x] Agent 02: Client Interview
- [x] Система сохранения результатов

### Phase 2: Core Agents (🚧 В процессе)
- [ ] Agent 03: Legal Analysis
- [ ] Agent 04: Land Search
- [ ] Agent 05: Cadastral Data
- [ ] Agent 06: Financial Calculator
- [ ] Agent 07: Document Preparation

### Phase 3: External Integrations
- [ ] Интеграция с Росреестром
- [ ] Интеграция с НСПД (Публичная кадастровая карта)
- [ ] Интеграция с Yandex Maps
- [ ] Парсинг Авито/Циан для рыночных цен

### Phase 4: User Interfaces
- [ ] Web-интерфейс
- [ ] Telegram Bot
- [ ] Мобильное приложение
- [ ] Система оповещений

## 🧪 Разработка и тестирование

### Запуск в режиме отладки

```bash
# Установите DEBUG=True в .env файле
DEBUG=True

# Запустите с подробным логированием
python main.py
```

### Структура агента

Каждый агент состоит из:
- `prompt.md` - Системный промпт с инструкциями
- Конфигурация в `config/agents_config.json`
- Результаты сохраняются в `output/{agent_id}/`

## 🤝 Вклад в проект

Мы приветствуем вклад в развитие проекта!

1. Fork репозиторий
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📝 Лицензия

MIT License

## 🐛 Известные проблемы и ограничения

1. **MVP ограничения**: Текущая версия включает только первые 2 агента
2. **API лимиты**: Используются лимиты Anthropic API
3. **Региональные ограничения**: Пока работает только с общей логикой РФ

## 🤝 Контакты

Для вопросов и предложений создавайте [Issue](https://github.com/f2re/land-search-claude-agents/issues)

## 📈 Статистика

![GitHub stars](https://img.shields.io/github/stars/f2re/land-search-claude-agents?style=social)
![GitHub forks](https://img.shields.io/github/forks/f2re/land-search-claude-agents?style=social)
![GitHub issues](https://img.shields.io/github/issues/f2re/land-search-claude-agents)
![GitHub license](https://img.shields.io/github/license/f2re/land-search-claude-agents)

---

⭐ **Star this repo** если проект показался вам полезным!

💡 **Поделитесь** с друзьями, которым это может быть интересно!

🚀 **Присоединяйтесь** к разработке новых агентов!