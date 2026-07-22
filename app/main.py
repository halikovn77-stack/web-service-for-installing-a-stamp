"""
Точка входа в приложение
Создаёт экземпляр Flask, регистрирует все Blueprint'ы и запускает сервер
"""


import os
from flask import Flask
from app.config import Config
from app.api.routes import api_bp   # API-эндпоинты
from app.web.views import web_bp    # Веб-интерфейс
from app.utils.logger import logger


def create_app():
    """
    Фабрика приложений Flask
    Регистрирует все Blueprint'ы и задаёт общие настройки
    """
    app = Flask(__name__)
    # Максимальный размер загружаемых данных (защита от слишком больших файлов)
    app.config['MAX_CONTENT_LENGHT'] = Config.MAX_FILE_SIZE

    # Регистрируем Blueprint'ы
    app.register_blueprint(api_bp)
    app.register_blueprint(web_bp)

    return app

# Создаём экземпляр приложени
app = create_app()


if __name__ == '__main__':
    # Создаём необходимые директории, если их нет
    os.makedirs(Config.LOG_DIR, exist_ok=True)
    os.makedirs(Config.TEMP_DIR, exist_ok=True)

    logger.info("Запуск Stamp Service...")
    # Запускаем сервер (в продакшене используйте Gunicorn)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)