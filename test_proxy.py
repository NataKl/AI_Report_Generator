"""
Тестовый скрипт для проверки настроек прокси
"""

import os
import sys
import codecs
from dotenv import load_dotenv

# Set UTF-8 encoding for Windows console
if sys.platform == "win32":
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

# Load environment variables
load_dotenv()

print("\n" + "="*60)
print("🔍 Проверка настроек прокси")
print("="*60 + "\n")

# Check proxy settings
https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')

if https_proxy:
    print("✅ HTTPS_PROXY настроен:")
    # Hide password in output
    if '@' in https_proxy:
        parts = https_proxy.split('@')
        if ':' in parts[0]:
            protocol_user = parts[0].split(':')[:2]
            masked = f"{protocol_user[0]}:{protocol_user[1]}:****@{parts[1]}"
        else:
            masked = https_proxy
    else:
        masked = https_proxy
    print(f"   {masked}")
else:
    print("❌ HTTPS_PROXY не настроен")
    print("   Добавьте в файл .env:")
    print("   HTTPS_PROXY=http://proxy-server:port\n")

if http_proxy:
    print("✅ HTTP_PROXY настроен:")
    print(f"   {http_proxy}")
else:
    print("ℹ️  HTTP_PROXY не настроен (не обязательно)")

print("\n" + "="*60)
print("📋 Настройки AI Provider")
print("="*60 + "\n")

ai_provider = os.getenv('AI_PROVIDER', 'openai')
print(f"Провайдер: {ai_provider}")

if ai_provider == 'openai':
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key:
        print(f"✅ OpenAI API Key: {'*' * 10}{api_key[-4:]}")
    else:
        print("❌ OpenAI API Key не настроен")
elif ai_provider == 'anthropic':
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if api_key:
        print(f"✅ Anthropic API Key: {'*' * 10}{api_key[-4:]}")
    else:
        print("❌ Anthropic API Key не настроен")

print("\n" + "="*60)
print("🧪 Тест подключения к AI")
print("="*60 + "\n")

try:
    from utils.ai_processor import AIProcessor
    
    print("Инициализирую AI процессор...")
    processor = AIProcessor()
    print("✅ AI процессор успешно инициализирован")
    
    if https_proxy or http_proxy:
        print("\n💡 Прокси должен использоваться для запросов к API")
        print("   При запросе вы увидите: '🌐 Используется прокси: ...'")
    else:
        print("\n⚠️  Прокси не настроен - прямое подключение к API")
        print("   Это может не работать в некоторых регионах")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n" + "="*60)
print("📝 Рекомендации")
print("="*60 + "\n")

if not (https_proxy or http_proxy):
    print("🔧 Для настройки прокси:")
    print("   1. Откройте файл .env")
    print("   2. Добавьте строку:")
    print("      HTTPS_PROXY=http://your-proxy:port")
    print("   3. Сохраните файл")
    print("   4. Запустите снова: python test_proxy.py")
    print("\n📖 Подробная инструкция: PROXY_SETUP.md")
else:
    print("✅ Прокси настроен!")
    print("   Теперь можно запустить: python main.py")
    print("   Или просмотреть логи: python view_logs.py")

print("\n" + "="*60 + "\n")
