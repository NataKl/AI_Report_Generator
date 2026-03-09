"""
AI Processor Module
Handles interaction with AI models (OpenAI/Anthropic) to analyze client dialogs
"""

import os
import json
from typing import Dict, Optional
from dotenv import load_dotenv
from .logger import setup_logger, mask_sensitive_data

# Load environment variables
load_dotenv()

# Setup logger
logger = setup_logger('ai_processor')


class AIProcessor:
    """Processor for analyzing client dialogs using AI models"""
    
    def __init__(self, provider: Optional[str] = None):
        """
        Initialize AI Processor
        
        Args:
            provider: AI provider ('openai' or 'anthropic'). 
                     If None, uses AI_PROVIDER from .env
        """
        self.provider = provider or os.getenv('AI_PROVIDER', 'openai').lower()
        logger.info(f"Initializing AI Processor with provider: {self.provider}")
        
        if self.provider == 'openai':
            self._init_openai()
        elif self.provider == 'anthropic':
            self._init_anthropic()
        else:
            error_msg = f"Unsupported AI provider: {self.provider}"
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    def _init_openai(self):
        """Initialize OpenAI client with proxy support"""
        try:
            from openai import OpenAI
            import httpx
            
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                error_msg = "OPENAI_API_KEY not found in environment variables"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            logger.debug(f"OpenAI API key found: {api_key[:10]}...")
            
            # Check for proxy settings
            https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
            http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
            
            # Configure client with proxy if provided
            if https_proxy or http_proxy:
                # Create httpx client with proxy
                proxy_url = https_proxy or http_proxy
                masked_proxy = mask_sensitive_data(proxy_url)
                logger.info(f"Configuring OpenAI client with proxy: {masked_proxy}")
                
                http_client = httpx.Client(
                    proxy=proxy_url,
                    timeout=60.0
                )
                self.client = OpenAI(api_key=api_key, http_client=http_client)
                print(f"🌐 Используется прокси: {masked_proxy}")
            else:
                logger.info("Configuring OpenAI client without proxy")
                self.client = OpenAI(api_key=api_key)
            
            self.model = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
            logger.info(f"OpenAI client initialized successfully. Model: {self.model}")
            
        except ImportError as e:
            error_msg = f"Required library not installed: {e}"
            logger.error(error_msg)
            raise ImportError(f"{error_msg}. Run: pip install openai httpx")
    
    def _init_anthropic(self):
        """Initialize Anthropic (Claude) client with proxy support"""
        try:
            import anthropic
            import httpx
            
            api_key = os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                error_msg = "ANTHROPIC_API_KEY not found in environment variables"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            logger.debug(f"Anthropic API key found: {api_key[:10]}...")
            
            # Check for proxy settings
            https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
            http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
            
            # Configure client with proxy if provided
            if https_proxy or http_proxy:
                proxy_url = https_proxy or http_proxy
                masked_proxy = mask_sensitive_data(proxy_url)
                logger.info(f"Configuring Anthropic client with proxy: {masked_proxy}")
                
                http_client = httpx.Client(
                    proxy=proxy_url,
                    timeout=60.0
                )
                self.client = anthropic.Anthropic(api_key=api_key, http_client=http_client)
                print(f"🌐 Используется прокси: {masked_proxy}")
            else:
                logger.info("Configuring Anthropic client without proxy")
                self.client = anthropic.Anthropic(api_key=api_key)
            
            self.model = os.getenv('ANTHROPIC_MODEL', 'claude-3-sonnet-20240229')
            logger.info(f"Anthropic client initialized successfully. Model: {self.model}")
            
        except ImportError as e:
            error_msg = f"Required library not installed: {e}"
            logger.error(error_msg)
            raise ImportError(f"{error_msg}. Run: pip install anthropic httpx")
    
    def _create_analysis_prompt(self, dialog_text: str) -> str:
        """
        Create prompt for AI to analyze the dialog
        
        Args:
            dialog_text: The client dialog transcription
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""Проанализируй следующую транскрибацию диалога с клиентом и извлеки ключевую информацию.

Транскрибация диалога:
{dialog_text}

Пожалуйста, проанализируй этот диалог и предоставь информацию в следующем JSON формате:
{{
    "client_name": "Имя клиента (если упоминается, иначе 'Не указано')",
    "topic": "Основная тема обсуждения",
    "main_request": "Главный запрос или проблема клиента",
    "mood": "Эмоциональное состояние клиента (позитивное/нейтральное/негативное)",
    "key_points": [
        "Ключевой пункт 1",
        "Ключевой пункт 2",
        "Ключевой пункт 3"
    ],
    "next_steps": [
        "Первое рекомендуемое действие",
        "Второе рекомендуемое действие",
        "Третье рекомендуемое действие"
    ],
    "timeline_and_budget": {{
        "timeline": "Желаемые сроки реализации (если упоминаются, иначе 'Не указано')",
        "budget": "Предполагаемый бюджет или ценовой диапазон (если упоминается, иначе 'Не указано')",
        "notes": "Дополнительные комментарии по срокам или бюджету (если есть)"
    }},
    "required_features": [
        "Обязательная функция/требование 1",
        "Обязательная функция/требование 2",
        "Обязательная функция/требование 3"
    ],
    "summary": "Краткое резюме диалога (2-3 предложения)"
}}

ВАЖНО: 
- next_steps должен быть массивом из 3-5 конкретных действий
- В timeline_and_budget извлеки информацию о желаемых сроках и бюджете, если они упоминаются
- В required_features укажи ключевые требования к финальному продукту, которые клиент упомянул
- Если информация не упоминается в диалоге, используй "Не указано" или пустой массив []

Верни ТОЛЬКО валидный JSON, без дополнительного текста."""
        
        return prompt
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """
        Parse AI response and extract JSON data
        
        Args:
            response_text: Raw response from AI
            
        Returns:
            Parsed JSON dictionary
        """
        logger.debug("Parsing AI response")
        
        try:
            # Try to find JSON in the response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                parsed_data = json.loads(json_str)
                logger.debug(f"Successfully parsed JSON with keys: {list(parsed_data.keys())}")
                return parsed_data
            else:
                error_msg = "No JSON found in AI response"
                logger.error(f"{error_msg}. Response: {response_text[:200]}...")
                raise ValueError(error_msg)
                
        except json.JSONDecodeError as e:
            error_msg = f"Failed to parse AI response as JSON: {e}"
            logger.error(f"{error_msg}. Response: {response_text[:200]}...")
            raise ValueError(error_msg)
    
    def process_dialog_with_openai(self, dialog_text: str) -> Dict:
        """
        Process dialog using OpenAI
        
        Args:
            dialog_text: The client dialog transcription
            
        Returns:
            Dictionary with analyzed data
        """
        logger.info("Processing dialog with OpenAI")
        logger.debug(f"Dialog length: {len(dialog_text)} characters")
        
        prompt = self._create_analysis_prompt(dialog_text)
        
        try:
            logger.debug(f"Sending request to OpenAI API. Model: {self.model}")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты профессиональный аналитик клиентских диалогов. Твоя задача - извлекать ключевую информацию из транскрибаций и структурировать её в JSON формате."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            logger.info("Received response from OpenAI API")
            response_text = response.choices[0].message.content
            logger.debug(f"Response length: {len(response_text)} characters")
            
            parsed_data = self._parse_ai_response(response_text)
            logger.info("Dialog processed successfully with OpenAI")
            
            return parsed_data
            
        except Exception as e:
            error_msg = f"Error processing dialog with OpenAI: {e}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg)
    
    def process_dialog_with_anthropic(self, dialog_text: str) -> Dict:
        """
        Process dialog using Anthropic (Claude)
        
        Args:
            dialog_text: The client dialog transcription
            
        Returns:
            Dictionary with analyzed data
        """
        logger.info("Processing dialog with Anthropic Claude")
        logger.debug(f"Dialog length: {len(dialog_text)} characters")
        
        prompt = self._create_analysis_prompt(dialog_text)
        
        try:
            logger.debug(f"Sending request to Anthropic API. Model: {self.model}")
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                temperature=0.7,
                system="Ты профессиональный аналитик клиентских диалогов. Твоя задача - извлекать ключевую информацию из транскрибаций и структурировать её в JSON формате.",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            logger.info("Received response from Anthropic API")
            response_text = message.content[0].text
            logger.debug(f"Response length: {len(response_text)} characters")
            
            parsed_data = self._parse_ai_response(response_text)
            logger.info("Dialog processed successfully with Anthropic")
            
            return parsed_data
            
        except Exception as e:
            error_msg = f"Error processing dialog with Anthropic: {e}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg)
    
    def process_dialog(self, dialog_text: str) -> Dict:
        """
        Process dialog using configured AI provider
        
        Args:
            dialog_text: The client dialog transcription
            
        Returns:
            Dictionary with analyzed data containing:
            - client_name: Client's name
            - topic: Main discussion topic
            - main_request: Client's main request
            - mood: Client's emotional state
            - key_points: List of key discussion points
            - next_steps: Recommended next actions
            - summary: Brief summary of the dialog
        """
        logger.info(f"Starting dialog processing with provider: {self.provider}")
        
        if not dialog_text or not dialog_text.strip():
            error_msg = "Dialog text cannot be empty"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.debug(f"Dialog text length: {len(dialog_text)} characters")
        
        if self.provider == 'openai':
            return self.process_dialog_with_openai(dialog_text)
        elif self.provider == 'anthropic':
            return self.process_dialog_with_anthropic(dialog_text)
        else:
            error_msg = f"Unsupported AI provider: {self.provider}"
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    def analyze_design_request(self, dialog_text: str) -> Dict:
        """
        Analyze design request dialog and extract design requirements + generate prompt for image
        
        Args:
            dialog_text: The client dialog transcription about design
            
        Returns:
            Dictionary with design analysis and image prompt
        """
        logger.info(f"Starting design request analysis with provider: {self.provider}")
        
        if not dialog_text or not dialog_text.strip():
            error_msg = "Dialog text cannot be empty"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.debug(f"Design dialog text length: {len(dialog_text)} characters")
        
        if self.provider == 'openai':
            return self._analyze_design_with_openai(dialog_text)
        elif self.provider == 'anthropic':
            return self._analyze_design_with_openai(dialog_text)  # Can use OpenAI for consistency
        else:
            error_msg = f"Unsupported AI provider: {self.provider}"
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    def _create_design_analysis_prompt(self, dialog_text: str) -> str:
        """Create prompt for analyzing design requirements"""
        prompt = f"""Проанализируй следующую транскрибацию диалога с клиентом о дизайне сайта.

Транскрибация диалога:
{dialog_text}

Извлеки всю ключевую информацию и создай промпт для генерации изображения дизайна сайта.

Верни данные в следующем JSON формате:
{{
    "client_name": "Имя клиента (если упоминается, иначе 'Не указано')",
    "topic": "Основная тема проекта",
    "main_request": "Главный запрос клиента по дизайну",
    "mood": "Эмоциональное состояние клиента (позитивное/нейтральное/негативное)",
    "design_requirements": [
        "Требование к дизайну 1",
        "Требование к дизайну 2",
        "Требование к дизайну 3"
    ],
    "key_points": [
        "Ключевой пункт 1",
        "Ключевой пункт 2"
    ],
    "timeline_and_budget": {{
        "timeline": "Желаемые сроки (если упоминаются, иначе 'Не указано')",
        "budget": "Предполагаемый бюджет (если упоминается, иначе 'Не указано')",
        "notes": "Дополнительные комментарии (если есть)"
    }},
    "next_steps": [
        "Рекомендуемое действие 1",
        "Рекомендуемое действие 2"
    ],
    "design_prompt": "Детальный промпт на английском языке для DALL-E для генерации дизайна сайта. Включи стиль, цветовую палитру, настроение, композицию, типографику. Промпт должен быть 2-3 предложения, описывающий website homepage design.",
    "summary": "Краткое резюме диалога (2-3 предложения)"
}}

ВАЖНО для design_prompt:
- Пиши промпт НА АНГЛИЙСКОМ языке
- Начни с "Modern website homepage design for..."
- Укажи стиль (minimalist, modern, creative, corporate, etc.)
- Укажи цветовую схему
- Укажи ключевые элементы дизайна
- Пример: "Modern website homepage design for creative agency, minimalist style with purple and pink gradients, lots of white space, bold typography, geometric shapes, clean layout, professional and innovative feel"

Верни ТОЛЬКО валидный JSON, без дополнительного текста."""
        
        return prompt
    
    def _analyze_design_with_openai(self, dialog_text: str) -> Dict:
        """Analyze design request using OpenAI"""
        logger.info("Processing design dialog with OpenAI")
        
        try:
            prompt = self._create_design_analysis_prompt(dialog_text)
            logger.debug(f"Design analysis prompt created, length: {len(prompt)}")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert design analyst and prompt engineer for DALL-E."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            response_text = response.choices[0].message.content
            logger.info("Received response from OpenAI for design analysis")
            logger.debug(f"Response length: {len(response_text)} characters")
            
            result = self._parse_ai_response(response_text)
            logger.info("Successfully parsed design analysis response")
            
            return result
            
        except Exception as e:
            error_msg = f"Error processing design dialog with OpenAI: {e}"
            logger.error(error_msg, exc_info=True)
            raise
    
    def generate_design_image(self, prompt: str, size: str = "1024x1024", quality: str = "standard") -> str:
        """
        Generate design image using OpenAI DALL-E
        
        Args:
            prompt: The prompt for image generation
            size: Image size (1024x1024, 1792x1024, or 1024x1792)
            quality: Image quality (standard or hd)
            
        Returns:
            URL of the generated image
        """
        logger.info(f"Generating design image with DALL-E, size: {size}, quality: {quality}")
        logger.debug(f"Image prompt: {prompt[:100]}...")
        
        try:
            if self.provider != 'openai':
                logger.warning(f"Provider {self.provider} doesn't support image generation, switching to OpenAI")
                # Initialize OpenAI client if needed
                if not hasattr(self, 'client') or self.client is None:
                    self._init_openai()
            
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size=size,
                quality=quality,
                n=1,
            )
            
            image_url = response.data[0].url
            logger.info(f"Successfully generated image: {image_url[:50]}...")
            
            return image_url
            
        except Exception as e:
            error_msg = f"Error generating design image: {e}"
            logger.error(error_msg, exc_info=True)
            raise


def process_dialog_with_ai(dialog_text: str, provider: Optional[str] = None) -> Dict:
    """
    Convenience function to process dialog with AI
    
    Args:
        dialog_text: The client dialog transcription
        provider: AI provider ('openai' or 'anthropic'). If None, uses .env setting
        
    Returns:
        Dictionary with analyzed data
        
    Example:
        >>> result = process_dialog_with_ai("Здравствуйте! У меня проблема с заказом...")
        >>> print(result['client_name'])
        >>> print(result['main_request'])
    """
    processor = AIProcessor(provider=provider)
    return processor.process_dialog(dialog_text)
