"""
Middleware для аутентификации по токену
Проверяет заголовок Authorization на всех защищённых эндпоинтах
"""


from functools import wraps
from flask import request, jsonify
from app.config import Config
from app.utils.logger import logger


def require_token(f):
    """
    Декоратор для проверки токена в заголовке Authorization
    Поддерживает форматы:
    - Authorization: Bearer <token>
    - Authorization: <token>
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"success": False, "error": "Отсутствует заголовок Authorization"}), 401
        
        # Извлекаем токен (убираем 'Bearer ' если есть)
        token = auth_header.split(" ")[1] if " " in auth_header else auth_header

        # Проверяем по словарю токенов
        if token not in Config.TOKENS.values():
            logger.warning(f"Неверный токен от {request.remote_addr}")
            return jsonify({"success": False, "error": "Недействительный токен"}), 401
        
        # Сохраняем идентификатор клиента в объекте запроса для логирования
        request.client_id = [k for k, v in Config.TOKENS.items() if v == token][0]
        return f(*args, **kwargs)
    return decorated