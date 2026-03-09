"""
AI Client Report Generator - Main Application
Automatically generates PDF reports from client dialog transcriptions using AI
"""

import os
import sys
from pathlib import Path
from typing import Optional
from utils.ai_processor import AIProcessor
from utils.pdf_generator import PDFGenerator
from utils.logger import setup_logger

# Set UTF-8 encoding for Windows console
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

# Setup logger
logger = setup_logger('main')


def read_dialog_from_file(file_path: str) -> str:
    """
    Read dialog transcription from a text file
    
    Args:
        file_path: Path to the text file
        
    Returns:
        Dialog text as string
    """
    logger.info(f"Reading dialog from file: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"File read successfully. Length: {len(content)} characters")
        return content
        
    except FileNotFoundError:
        error_msg = f"Файл не найден: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    except Exception as e:
        error_msg = f"Ошибка при чтении файла: {e}"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg)


def read_dialog_from_input() -> str:
    """
    Read dialog transcription from user input (multiline)
    
    Returns:
        Dialog text as string
    """
    print("\n" + "="*60)
    print("📝 Введите транскрибацию диалога (для завершения ввода нажмите Ctrl+D или Ctrl+Z)")
    print("="*60 + "\n")
    
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    
    return "\n".join(lines)


def generate_standard_report(dialog_text: str, output_filename: Optional[str] = None) -> str:
    """
    Generate standard PDF report from dialog text
    
    Args:
        dialog_text: The client dialog transcription
        output_filename: Optional custom filename for the PDF
        
    Returns:
        Path to the generated PDF file
    """
    logger.info("="*60)
    logger.info("Starting STANDARD report generation process")
    logger.info("="*60)
    
    try:
        # Step 1: Process dialog with AI
        print("\n🤖 Анализирую диалог с помощью ИИ...")
        logger.info("Step 1: Processing dialog with AI")
        
        ai_processor = AIProcessor()
        analyzed_data = ai_processor.process_dialog(dialog_text)
        
        logger.info("AI analysis completed successfully")
        logger.debug(f"Analyzed data: {analyzed_data}")
        
        print("✅ Анализ завершён успешно!")
        print(f"   - Клиент: {analyzed_data.get('client_name', 'Не указано')}")
        print(f"   - Тема: {analyzed_data.get('topic', 'N/A')}")
        print(f"   - Настроение: {analyzed_data.get('mood', 'N/A')}")
        
        # Step 2: Generate PDF report
        print("\n📄 Генерирую PDF-отчёт...")
        logger.info("Step 2: Generating PDF report")
        
        pdf_generator = PDFGenerator()
        pdf_path = pdf_generator.generate_report(
            data=analyzed_data,
            template_name="report_template.html",
            filename=output_filename
        )
        
        logger.info(f"Report generation completed successfully: {pdf_path}")
        
        return pdf_path
        
    except Exception as e:
        error_msg = f"Ошибка при генерации отчёта: {e}"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg)


def generate_design_report(dialog_text: str, output_filename: Optional[str] = None) -> str:
    """
    Generate design PDF report with AI-generated design image
    
    Args:
        dialog_text: The client dialog transcription about design
        output_filename: Optional custom filename for the PDF
        
    Returns:
        Path to the generated PDF file
    """
    logger.info("="*60)
    logger.info("Starting DESIGN report generation process")
    logger.info("="*60)
    
    try:
        # Step 1: Analyze design request with AI
        print("\n🤖 Анализирую запрос на дизайн с помощью ИИ...")
        logger.info("Step 1: Analyzing design request with AI")
        
        ai_processor = AIProcessor(provider='openai')  # Force OpenAI for DALL-E
        analyzed_data = ai_processor.analyze_design_request(dialog_text)
        
        logger.info("AI design analysis completed successfully")
        logger.debug(f"Analyzed design data: {analyzed_data}")
        
        print("✅ Анализ завершён успешно!")
        print(f"   - Клиент: {analyzed_data.get('client_name', 'Не указано')}")
        print(f"   - Тема: {analyzed_data.get('topic', 'N/A')}")
        print(f"   - Настроение: {analyzed_data.get('mood', 'N/A')}")
        
        # Step 2: Generate design image with DALL-E
        design_prompt = analyzed_data.get('design_prompt')
        if design_prompt:
            print(f"\n🎨 Генерирую дизайн с помощью DALL-E...")
            print(f"   Промпт: {design_prompt[:80]}...")
            logger.info("Step 2: Generating design image with DALL-E")
            
            image_url = ai_processor.generate_design_image(design_prompt)
            logger.info(f"Design image generated: {image_url[:50]}...")
            
            print("✅ Дизайн сгенерирован успешно!")
        else:
            logger.warning("No design prompt found in analyzed data")
            image_url = None
            print("⚠️  Промпт для дизайна не найден, продолжаем без изображения")
        
        # Step 3: Generate PDF report with design
        print("\n📄 Генерирую PDF-отчёт с дизайном...")
        logger.info("Step 3: Generating PDF report with design")
        
        pdf_generator = PDFGenerator()
        pdf_path = pdf_generator.generate_report(
            data=analyzed_data,
            template_name="design_report_template.html",
            filename=output_filename,
            design_image_url=image_url
        )
        
        logger.info(f"Design report generation completed successfully: {pdf_path}")
        
        return pdf_path
        
    except Exception as e:
        error_msg = f"Ошибка при генерации отчёта с дизайном: {e}"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg)


def main():
    """Main application entry point"""
    logger.info("="*60)
    logger.info("AI Client Report Generator started")
    logger.info("="*60)
    
    print("\n" + "="*60)
    print("🎯 AI Client Report Generator")
    print("   Автоматическая генерация PDF-отчётов по диалогам с клиентами")
    print("="*60)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        logger.warning(".env file not found")
        print("\n⚠️  ПРЕДУПРЕЖДЕНИЕ: Файл .env не найден!")
        print("   Пожалуйста, создайте файл .env на основе env.example")
        print("   и добавьте ваш API ключ OpenAI или Anthropic.")
        print("\n   Пример содержимого .env:")
        print("   OPENAI_API_KEY=your_api_key_here")
        print("   AI_PROVIDER=openai")
        return
    
    try:
        # Step 1: Choose report type
        print("\n📊 Выберите тип отчёта:")
        print("   1. Стандартный отчёт (анализ диалога)")
        print("   2. Отчёт с дизайном (генерация изображения дизайна сайта)")
        
        report_type = input("\nВаш выбор (1/2): ").strip()
        logger.info(f"User selected report type: {report_type}")
        
        if report_type not in ["1", "2"]:
            logger.warning(f"Invalid report type: {report_type}")
            print("\n❌ Неверный выбор типа отчёта. Завершение работы.")
            return
        
        # Step 2: Ask user for input method
        print("\n📥 Выберите способ ввода диалога:")
        print("   1. Загрузить из файла")
        print("   2. Ввести вручную")
        print("   3. Использовать тестовый пример")
        
        choice = input("\nВаш выбор (1/2/3): ").strip()
        logger.info(f"User selected input option: {choice}")
        
        dialog_text = ""
        
        if choice == "1":
            # Read from file
            file_path = input("\n📂 Введите путь к файлу с транскрибацией: ").strip()
            logger.info(f"User provided file path: {file_path}")
            dialog_text = read_dialog_from_file(file_path)
            
        elif choice == "2":
            # Manual input
            logger.info("User selected manual input")
            dialog_text = read_dialog_from_input()
            logger.info(f"Manual input received. Length: {len(dialog_text)} characters")
            
        elif choice == "3":
            # Test example - different based on report type
            if report_type == "1":
                logger.info("Using standard test example dialog")
                test_file = "example_dialog.txt"
                if os.path.exists(test_file):
                    dialog_text = read_dialog_from_file(test_file)
                    print(f"\n✅ Используется тестовый файл: {test_file}")
                else:
                    dialog_text = """
Здравствуйте! Меня зовут Анна Петрова. Я звоню по поводу заказа №12345.

Я заказала ноутбук три недели назад, но он до сих пор не пришёл. На сайте статус заказа не обновляется. 
Я очень обеспокоена, потому что этот ноутбук мне срочно нужен для работы.

Можете ли вы проверить, где находится мой заказ? И если возможно, ускорить доставку?

Спасибо за помощь. Надеюсь на скорое решение проблемы.
                    """
                    print("\n✅ Используется встроенный тестовый диалог")
            else:
                logger.info("Using design test example dialog")
                test_file = "example_design_dialog.txt"
                if os.path.exists(test_file):
                    dialog_text = read_dialog_from_file(test_file)
                    print(f"\n✅ Используется тестовый файл: {test_file}")
                else:
                    print("\n❌ Файл example_design_dialog.txt не найден!")
                    return
            
        else:
            logger.warning(f"Invalid choice: {choice}")
            print("\n❌ Неверный выбор. Завершение работы.")
            return
        
        # Check if dialog text is not empty
        if not dialog_text.strip():
            logger.error("Dialog text is empty")
            print("\n❌ Ошибка: Текст диалога пуст!")
            return
        
        # Step 3: Generate report based on type
        if report_type == "1":
            pdf_path = generate_standard_report(dialog_text)
        else:
            pdf_path = generate_design_report(dialog_text)
        
        # Success message
        print("\n" + "="*60)
        print("✅ ОТЧЁТ УСПЕШНО СОЗДАН!")
        print(f"📄 Файл сохранён: {pdf_path}")
        print("="*60 + "\n")
        
        logger.info("="*60)
        logger.info("Report generation completed successfully")
        logger.info("="*60)
        
    except KeyboardInterrupt:
        logger.warning("Operation interrupted by user")
        print("\n\n❌ Операция прервана пользователем.")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ ОШИБКА: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
