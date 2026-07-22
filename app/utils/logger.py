"""
Модуль настройки логирования
Создаёт два файла логов: app.log (все события) и errors.log (только ошибки)
Добавляет в логи уникальный идентификатор запроса (request_id)
"""


import logging
import os 
from logging.handlers import RotatingFileHandler
from app.config import Config


class RequestIdFilter(logging.Filter):
    """
    Фильтр, добавляющий в запись лога идентификатор запроса (request_id)
    """

    def filter(self, record):
        record.request_id = getattr(record, 'request_id', 'N/A')
        return True
    

def setup_logging():
    """
    Настройка логирования:
    - app.log — все сообщения уровня INFO и выше
    - errors.log — только ERROR и выше
    - ротация файлов (10 МБ на файл, до 10 бэкапов)
    - вывод в консоль (для разработки)
    """

    # Создаём директорию для логов, если её нет
    os.makedirs(Config.LOG_DIR, exist_ok=True)
    
    logger = logging.getLogger('stamp_service')
    logger.setLevel(getattr(logging, Config.LOG_LEVEL))
    logger.handlers.clear()  # убираем возможные дублирующиеся хендлеры

    request_filter = RequestIdFilter()

    # Хендлер для всех логов (app.log)
    app_handler = RotatingFileHandler(
        Config.APP_LOG_FILE, maxBytes=10*1024*1024, backupCount=10
    )
    app_handler.setLevel(logging.INFO)
    app_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s')
    app_handler.setFormatter(app_formatter)
    app_handler.addFilter(request_filter)
    logger.addHandler(app_handler)

    # Хендлер только для ошибок (errors.log)
    error_handler = RotatingFileHandler(
        Config.ERROR_LOG_FILE, maxBytes=10*1024*1024, backupCount=10
    )
    error_handler.setLevel(logging.ERROR)
    error_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s\n%(exc_info)s')
    error_handler.setFormatter(error_formatter)
    error_handler.addFilter(request_filter)
    logger.addHandler(error_handler)

    # Консольный хендлер (для отладки)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(app_formatter)
    console_handler.addFilter(request_filter)
    logger.addHandler(console_handler)

    return logger

# Создаём глобальный экземпляр логгера, который импортируется в других модулях
logger = setup_logging()