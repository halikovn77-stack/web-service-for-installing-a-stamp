"""
Модуль конфигурации приложения
Загружает переменные окружения из файла .env и определяет настройки
"""


import os
from dotenv import load_dotenv


load_dotenv()


class Config:
    """Класс конфигурации приложения"""
    
    # Словарь токенов клиентов (для аутентификации)
    TOKENS = {
        'client_1': os.getenv("CLIENT_1_TOKEN", "token_1_secure"),
    }
    # Разрешённые MIME-типы файлов
    ALLOWED_MIME_TYPES = [
        'image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'application/pdf'
    ]

    # Максимальный размер загружаемого файла (50 МБ)
    MAX_FILE_SIZE = 50 * 1024 * 1024

    # Директории для логов
    LOG_DIR = 'logs'
    APP_LOG_FILE = 'logs/app.log'
    ERROR_LOG_FILE = 'logs/errors.log'
    LOG_LEVEL = 'INFO'

    # Временная директория для загрузок
    TEMP_DIR = 'uploads'
    # Настройки сервера
    HOST = '0.0.0.0'
    PORT = 8000
    DEBUG = False