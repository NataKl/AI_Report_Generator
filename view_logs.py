"""
Log Viewer Script
Convenient tool to view application logs
"""

import os
import sys
import codecs
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == "win32":
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())


def list_log_files():
    """List all available log files"""
    log_dir = Path("logs")
    
    if not log_dir.exists():
        print("❌ Папка logs не найдена!")
        return []
    
    log_files = sorted(log_dir.glob("*.log"), key=lambda x: x.stat().st_mtime, reverse=True)
    
    if not log_files:
        print("❌ Лог-файлы не найдены!")
        return []
    
    print("\n" + "="*60)
    print("📋 Доступные лог-файлы:")
    print("="*60 + "\n")
    
    for idx, log_file in enumerate(log_files, 1):
        size = log_file.stat().st_size
        mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
        print(f"{idx}. {log_file.name}")
        print(f"   Размер: {size/1024:.2f} KB | Изменён: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
    
    return log_files


def view_log_file(file_path: Path, lines: int = None):
    """View contents of a log file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.readlines()
        
        print("\n" + "="*60)
        print(f"📄 Просмотр: {file_path.name}")
        print("="*60 + "\n")
        
        if lines:
            # Show last N lines
            content = content[-lines:]
            print(f"(Показаны последние {lines} строк)\n")
        
        for line in content:
            print(line.rstrip())
        
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"❌ Ошибка при чтении файла: {e}")


def search_in_logs(search_term: str):
    """Search for a term in all log files"""
    log_dir = Path("logs")
    log_files = list(log_dir.glob("*.log"))
    
    print("\n" + "="*60)
    print(f"🔍 Поиск: '{search_term}'")
    print("="*60 + "\n")
    
    found = False
    
    for log_file in log_files:
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            matches = [(idx+1, line.rstrip()) for idx, line in enumerate(lines) 
                      if search_term.lower() in line.lower()]
            
            if matches:
                found = True
                print(f"📁 {log_file.name}:")
                for line_num, line in matches[:10]:  # Show max 10 matches per file
                    print(f"   Строка {line_num}: {line}")
                print()
        
        except Exception as e:
            print(f"❌ Ошибка при чтении {log_file.name}: {e}")
    
    if not found:
        print(f"❌ Ничего не найдено по запросу: '{search_term}'")
    
    print("="*60 + "\n")


def main():
    """Main function"""
    print("\n" + "="*60)
    print("📊 AI Report - Log Viewer")
    print("="*60)
    
    while True:
        print("\n📋 Выберите действие:")
        print("   1. Показать список лог-файлов")
        print("   2. Просмотреть полный лог-файл")
        print("   3. Показать последние N строк")
        print("   4. Поиск в логах")
        print("   5. Показать только ошибки")
        print("   0. Выход")
        
        choice = input("\nВаш выбор: ").strip()
        
        if choice == "0":
            print("\n👋 До свидания!")
            break
        
        elif choice == "1":
            list_log_files()
        
        elif choice == "2":
            log_files = list_log_files()
            if log_files:
                try:
                    idx = int(input("\nВведите номер файла: ").strip()) - 1
                    if 0 <= idx < len(log_files):
                        view_log_file(log_files[idx])
                    else:
                        print("❌ Неверный номер файла!")
                except ValueError:
                    print("❌ Введите число!")
        
        elif choice == "3":
            log_files = list_log_files()
            if log_files:
                try:
                    idx = int(input("\nВведите номер файла: ").strip()) - 1
                    lines = int(input("Сколько последних строк показать? ").strip())
                    if 0 <= idx < len(log_files):
                        view_log_file(log_files[idx], lines=lines)
                    else:
                        print("❌ Неверный номер файла!")
                except ValueError:
                    print("❌ Введите число!")
        
        elif choice == "4":
            search_term = input("\n🔍 Введите поисковый запрос: ").strip()
            if search_term:
                search_in_logs(search_term)
            else:
                print("❌ Поисковый запрос не может быть пустым!")
        
        elif choice == "5":
            # Show error logs
            error_log = Path("logs") / f"ai_report_errors_{datetime.now().strftime('%Y-%m-%d')}.log"
            if error_log.exists() and error_log.stat().st_size > 0:
                view_log_file(error_log)
            else:
                print("\n✅ Ошибок не найдено! Лог ошибок пуст.")
        
        else:
            print("❌ Неверный выбор!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана пользователем.")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
