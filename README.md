# 🎯 AI Client Report Generator

Автоматическая генерация профессиональных PDF-отчётов по диалогам с клиентами с использованием искусственного интеллекта.

## 📋 Описание проекта

AI Client Report Generator — это Python-приложение, которое автоматически анализирует транскрибации диалогов с клиентами с помощью AI (OpenAI GPT или Anthropic Claude) и создаёт структурированные PDF-отчёты с красивым дизайном.

### ✨ Основные возможности

- 🤖 **AI-анализ диалогов** — автоматическое извлечение ключевой информации
- 📄 **Генерация PDF** — создание профессиональных отчётов с HTML-шаблонами
- 🎨 **Красивый дизайн** — современный и читаемый визуальный стиль
- 🔄 **Гибкость** — поддержка OpenAI и Anthropic API
- 📥 **Удобный ввод** — из файла, вручную или тестовый пример
- 🌐 **Поддержка прокси** — работа через HTTP/HTTPS/SOCKS5 прокси
- 📊 **Детальное логирование** — отслеживание всех операций с маскировкой чувствительных данных

### 📊 Что извлекает AI из диалога:

- Имя клиента
- Основная тема обсуждения
- Главный запрос клиента
- Эмоциональное состояние
- Ключевые пункты беседы
- Рекомендуемые следующие шаги
- Краткое резюме

## 🏗️ Архитектура проекта

```
AI_Report/
├── main.py                     # Основной файл приложения
├── requirements.txt            # Зависимости проекта
├── env.example                 # Пример файла с переменными окружения
├── .env                        # Конфигурация (не в Git)
├── .gitignore                  # Git ignore файл
├── README.md                   # Документация проекта
├── templates/
│   └── report_template.html   # HTML-шаблон для PDF отчётов
├── reports/                    # Папка для сохранения PDF отчётов
├── logs/                       # Лог-файлы приложения
│   ├── ai_report_YYYY-MM-DD.log
│   └── ai_report_errors_YYYY-MM-DD.log
└── utils/
    ├── __init__.py
    ├── ai_processor.py         # Модуль для работы с AI
    ├── pdf_generator.py        # Модуль для генерации PDF
    └── logger.py               # Модуль логирования
```

## 🔧 Технические требования

### Используемые библиотеки:

- **openai** — работа с OpenAI GPT API
- **anthropic** — работа с Anthropic Claude API (опционально)
- **jinja2** — шаблонизатор для HTML
- **weasyprint** — конвертация HTML в PDF
- **python-dotenv** — управление переменными окружения
- **flask** — (опционально) для API-интерфейса

### Системные требования:

- Python 3.8 или выше
- Windows / Linux / macOS
- Интернет-соединение для API запросов

## 🚀 Установка и настройка

### 1. Клонирование репозитория

```bash
git clone <repository_url>
cd AI_Report
```

### 2. Создание виртуального окружения

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

**Примечание для Windows:** WeasyPrint требует GTK3. Если возникнут проблемы с установкой, следуйте [официальной инструкции](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation).

### 4. Настройка переменных окружения

Скопируйте файл `env.example` в `.env`:

**Windows:**
```bash
copy env.example .env
```

**Linux/macOS:**
```bash
cp env.example .env
```

Откройте файл `.env` и добавьте ваш API ключ:

```env
# OpenAI API Configuration
OPENAI_API_KEY=sk-your-actual-api-key-here

# Anthropic (Claude) API Configuration (optional)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# AI Provider: 'openai' or 'anthropic'
AI_PROVIDER=openai

# Model Configuration
OPENAI_MODEL=gpt-4-turbo-preview
ANTHROPIC_MODEL=claude-3-sonnet-20240229
```

### 5. Получение API ключа

**OpenAI:**
1. Зарегистрируйтесь на [platform.openai.com](https://platform.openai.com/)
2. Перейдите в раздел API Keys
3. Создайте новый ключ и скопируйте его

**Anthropic (опционально):**
1. Зарегистрируйтесь на [console.anthropic.com](https://console.anthropic.com/)
2. Создайте API ключ в настройках

## 💻 Использование

### Запуск основного приложения

```bash
python main.py
```

Программа предложит выбрать способ ввода диалога:

1. **Загрузить из файла** — укажите путь к текстовому файлу с транскрибацией
2. **Ввести вручную** — введите текст диалога в консоли (Ctrl+D или Ctrl+Z для завершения)
3. **Использовать тестовый пример** — запустит генерацию на встроенном примере

### Примеры использования

#### Пример 1: Из файла

Создайте файл `dialog.txt` с транскрибацией:

```
Здравствуйте! Меня зовут Иван Петров. Я звоню по поводу заказа.
У меня проблема с доставкой...
```

Запустите:
```bash
python main.py
# Выберите опцию 1 и укажите путь к файлу
```

#### Пример 2: Программное использование

```python
from utils.ai_processor import process_dialog_with_ai
from utils.pdf_generator import generate_pdf_report

# Текст диалога
dialog = """
Здравствуйте! Меня зовут Анна. 
Я хочу оформить возврат товара...
"""

# Анализ с помощью AI
analyzed_data = process_dialog_with_ai(dialog)

# Генерация PDF
pdf_path = generate_pdf_report(analyzed_data)
print(f"Отчёт создан: {pdf_path}")
```

## 📁 Структура сгенерированного отчёта

PDF-отчёт включает следующие разделы:

- 📊 **Заголовок** — дата и время создания отчёта
- 👤 **Информация о клиенте** — имя и эмоциональное состояние
- 💬 **Тема обсуждения** — о чём была беседа
- ❓ **Основной запрос** — главная проблема или вопрос клиента
- 📝 **Резюме** — краткое содержание диалога
- ✓ **Ключевые пункты** — важные моменты беседы
- ➡️ **Рекомендуемые действия** — следующие шаги

## 🎨 Кастомизация

### Изменение HTML-шаблона

Отредактируйте файл `templates/report_template.html` для изменения дизайна отчёта:

```html
<!-- Добавьте свои стили в секцию <style> -->
<style>
    .header h1 {
        color: #your-color;
    }
</style>
```

### Изменение AI-промпта

Отредактируйте метод `_create_analysis_prompt()` в `utils/ai_processor.py` для изменения логики анализа.

### Использование другой AI модели

В файле `.env` измените модель:

```env
# Для OpenAI
OPENAI_MODEL=gpt-4
# или
OPENAI_MODEL=gpt-3.5-turbo

# Для Anthropic
ANTHROPIC_MODEL=claude-3-opus-20240229
```

## 📚 API документация

### AIProcessor

```python
from utils.ai_processor import AIProcessor

processor = AIProcessor(provider='openai')
result = processor.process_dialog(dialog_text)
```

**Методы:**
- `process_dialog(dialog_text)` — анализирует диалог и возвращает структурированные данные

**Возвращаемые данные:**
```python
{
    "client_name": str,
    "topic": str,
    "main_request": str,
    "mood": str,
    "key_points": List[str],
    "next_steps": str,
    "summary": str
}
```

### PDFGenerator

```python
from utils.pdf_generator import PDFGenerator

generator = PDFGenerator()
pdf_path = generator.generate_report(data)
```

**Методы:**
- `generate_report(data, template_name, filename)` — создаёт PDF отчёт
- `render_template(template_name, data)` — рендерит HTML из шаблона
- `html_to_pdf(html_content, output_path)` — конвертирует HTML в PDF

## 📊 Логирование

Проект включает полноценную систему логирования для отслеживания работы и диагностики проблем.

### Просмотр логов

**Интерактивный просмотрщик:**
```bash
python view_logs.py
```

**Командная строка:**
```bash
# Последние 20 строк
Get-Content logs\ai_report_2026-03-09.log -Tail 20

# Поиск по ключевому слову
Get-Content logs\*.log | Select-String "proxy"

# Только ошибки
Get-Content logs\ai_report_errors_2026-03-09.log
```

### Что логируется

- ✅ Инициализация компонентов
- ✅ Настройки прокси (с маскировкой паролей)
- ✅ Запросы к AI API
- ✅ Генерация PDF
- ✅ Все ошибки с traceback

**Подробнее:** См. `LOGGING_GUIDE.md`

## 🌐 Работа через прокси

Проект поддерживает работу через прокси-сервер для доступа к OpenAI/Anthropic API.

### Настройка прокси

Добавьте в файл `.env`:

```env
HTTPS_PROXY=http://your-proxy-server:port
```

**Примеры:**
```env
# Простой прокси
HTTPS_PROXY=http://proxy.example.com:8080

# С авторизацией
HTTPS_PROXY=http://username:password@proxy.example.com:8080

# SOCKS5
HTTPS_PROXY=socks5://127.0.0.1:1080
```

**Проверка настроек:**
```bash
python test_proxy.py
```

**Подробнее:** См. `PROXY_SETUP.md`

## 🐛 Решение проблем

### WeasyPrint не устанавливается

**Windows:**
```bash
# Установите GTK3 через pip
pip install pipwin
pipwin install pycairo
pipwin install PyGObject
pip install weasyprint
```

Или используйте [GTK installer для Windows](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer).

### Ошибка "API key not found"

Убедитесь, что:
1. Файл `.env` создан и находится в корневой папке проекта
2. В `.env` указан правильный API ключ
3. Нет лишних пробелов в `.env` файле

### PDF не генерируется

Проверьте:
1. Наличие папки `reports/` в корне проекта
2. Права на запись в эту папку
3. Корректность данных от AI (должны быть все обязательные поля)

## 🔐 Безопасность

- ⚠️ **Никогда** не коммитьте файл `.env` в Git
- 🔒 Храните API ключи в безопасности
- 📝 Используйте переменные окружения для чувствительных данных
- 🚫 Добавьте `.env` в `.gitignore` (уже включено)

## 📝 Лицензия

Этот проект создан в образовательных целях. Используйте свободно для личных и коммерческих проектов.

## 👨‍💻 Автор

Создано с использованием современных AI технологий.

## 🤝 Вклад в проект

Предложения и улучшения приветствуются! Создавайте Issues и Pull Requests.

## 📞 Поддержка

Если у вас возникли вопросы или проблемы, создайте Issue в репозитории проекта.

---

**Сделано с ❤️ и AI**
