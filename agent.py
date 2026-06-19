"""
Главный файл запуска агента
"""

import os
import logging
from dotenv import load_dotenv
from bnbagent.erc8183.server import create_erc8183_app
from service import on_job

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """
    Главная функция запуска агента
    """
    # Проверяем обязательные переменные окружения
    required_vars = ['WALLET_PASSWORD']
    if not os.getenv('ERC8183_AGENT_URL'):
        logger.warning("ERC8183_AGENT_URL не задан. Будет использован LocalStorageProvider с file:// URL")
    
    # Создаем приложение с нашим обработчиком
    logger.info("Создание приложения агента...")
    app = create_erc8183_app(on_job=on_job)
    
    # Получаем порт из переменной окружения или используем 8003
    port = int(os.getenv('PORT', 8003))
    
    logger.info(f"Запуск агента на порту {port}")
    logger.info("Доступные эндпоинты:")
    logger.info("  - POST /erc8183/negotiate - Согласование цены")
    logger.info("  - GET  /erc8183/status   - Статус агента")
    logger.info("  - GET  /erc8183/health   - Проверка здоровья")
    logger.info("  - GET  /erc8183/job/{id} - Информация о задании")
    
    # Запускаем сервер через Uvicorn
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )

if __name__ == "__main__":
    main()