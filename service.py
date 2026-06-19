"""
Сервисный модуль агента для поиска новостей через DuckDuckGo
"""

import asyncio
import logging
from typing import Dict, Any, Tuple
from datetime import datetime

from duckduckgo_search import DDGS

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class NewsSearchAgent:
    """
    Агент для поиска новостей с использованием DuckDuckGo
    """
    
    def __init__(self, max_results: int = 5):
        """
        Инициализация агента
        
        Args:
            max_results: Максимальное количество новостей в ответе
        """
        self.max_results = max_results
        logger.info(f"Агент инициализирован. Максимум результатов: {max_results}")
    
    async def search_news(self, query: str) -> str:
        """
        Асинхронный поиск новостей через DuckDuckGo
        
        Args:
            query: Поисковый запрос
            
        Returns:
            str: Форматированный список новостей
        """
        logger.info(f"Поиск новостей по запросу: {query}")
        
        try:
            # DuckDuckGo API не асинхронный, поэтому запускаем в отдельном потоке
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None, 
                self._search_news_sync, 
                query
            )
            
            if not results:
                return f"По вашему запросу '{query}' ничего не найдено."
            
            # Форматируем результаты
            response = self._format_results(results)
            logger.info(f"Найдено {len(results)} новостей")
            return response
            
        except Exception as e:
            error_msg = f"Ошибка при поиске новостей: {str(e)}"
            logger.error(error_msg)
            return f"⚠️ {error_msg}"
    
    def _search_news_sync(self, query: str) -> list:
        """
        Синхронный метод поиска новостей (выполняется в отдельном потоке)
        
        Args:
            query: Поисковый запрос
            
        Returns:
            list: Список найденных новостей
        """
        with DDGS() as ddgs:
            # Ищем новости за последнюю неделю
            results = list(ddgs.news(
                keywords=query,
                region='wt-wt',  # Весь мир
                safesearch='moderate',
                timelimit='7d',  # За последние 7 дней
                max_results=self.max_results
            ))
        return results
    
    def _format_results(self, results: list) -> str:
        """
        Форматирование результатов поиска в читаемый текст
        
        Args:
            results: Список новостей
            
        Returns:
            str: Отформатированный текст
        """
        output = [f"📰 **Найдено {len(results)} новостей:**\n"]
        
        for i, item in enumerate(results, 1):
            title = item.get('title', 'Без названия')
            source = item.get('source', 'Неизвестный источник')
            date = item.get('date', 'Дата неизвестна')
            url = item.get('url', '#')
            body = item.get('body', '')
            
            # Ограничиваем описание до 200 символов
            if len(body) > 200:
                body = body[:200] + "..."
            
            output.append(f"**{i}. {title}**")
            output.append(f"   📅 {date} | 🏢 {source}")
            output.append(f"   📝 {body}")
            output.append(f"   🔗 {url}\n")
        
        return "\n".join(output)


# Функция-обработчик, которая будет вызываться для каждого задания
def on_job(job: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """
    Основная функция обработки задания
    
    Args:
        job: Словарь с данными задания (содержит description, budget, client и др.)
        
    Returns:
        Tuple[str, Dict[str, Any]]: 
            - str: Результат работы (текст новостей)
            - Dict: Метаданные (количество найденных статей, время выполнения и т.д.)
    """
    logger.info(f"Получено задание: {job.get('jobId')}")
    logger.info(f"Описание: {job.get('description')}")
    logger.info(f"Клиент: {job.get('client')}")
    logger.info(f"Бюджет: {job.get('budget')}")
    
    # Извлекаем поисковый запрос из описания задания
    description = job.get('description', '')
    
    # Можно использовать продвинутую логику извлечения запроса
    # Например, если описание начинается с "search:", то извлекаем запрос
    if description.lower().startswith('search:'):
        query = description[7:].strip()
    else:
        # Или просто используем все описание как запрос
        query = description
    
    # Создаем экземпляр агента
    agent = NewsSearchAgent(max_results=5)
    
    # Выполняем поиск (синхронно, но внутри используется asyncio)
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(agent.search_news(query))
    finally:
        loop.close()
    
    # Метаданные для клиента
    metadata = {
        "query": query,
        "timestamp": datetime.now().isoformat(),
        "agent_version": "1.0.0",
        "search_engine": "DuckDuckGo",
        "max_results": agent.max_results
    }
    
    logger.info(f"Задание {job.get('jobId')} выполнено")
    return result, metadata