"""
Middleware для логирования всех запросов и ответов
Генерирует уникальный request_id для каждого запроса и добавляет его в логи
"""


from functools import wraps
from flask import request, g, make_response
import uuid
from app.utils.logger import logger


def log_request(f):
    """
    Декоратор для логирования всех запросов и ответов
    Генерирует уникальный request_id и добавляет его в логи
    """
    
    @wraps(f)
    def decorated(*args, **kwargs):
        # Генерируем ID запроса
        request_id = str(uuid.uuid4())
        g.request_id = request_id  # сохраняем в глобальный контекст Flask
        
        client = getattr(request, 'client_id', 'unknown')
        logger.info(
            f"ЗАПРОС: {request.method} {request.path} | "
            f"Клиент: {client} | IP: {request.remote_addr}"
        )
        
        try:
            # Выполняем декорируемую функцию
            result = f(*args, **kwargs)
            
            # Нормализуем ответ с помощью make_response
            # Flask умеет обрабатывать: строки, кортежи (response, status, headers), Response объекты
            response = make_response(result)
            status_code = response.status_code
            
            status = "УСПЕХ" if status_code < 400 else "ОШИБКА"
            logger.info(f"ОТВЕТ: {status_code} | Статус: {status}")
            
            return response
            
        except Exception as e:
            logger.error(f"Исключение в запросе: {e}", exc_info=True)
            raise
    return decorated