"""
Модуль для валидации загружаемых файлов
"""


import magic
from app.config import Config


def validate_file(file_data):
    """
    Проверяет файл на соответствие ограничениям:
    - размер не превышает MAX_FILE_SIZE
    - MIME-тип входит в ALLOWED_MIME_TYPES
    
    Возвращает MIME-тип или выбрасывает ValueError
    """
    # Проверка размера
    if len(file_data) > Config.MAX_FILE_SIZE:
        raise ValueError(f"Размер файла превышает {Config.MAX_FILE_SIZE // (1024*1024)} МБ")
    # Определение MIME-типа через python-magic
    try:
        mime_type = magic.from_buffer(file_data, mime=True)
    except Exception as e:
        raise ValueError(f"Не удалось определить тип файла: {e}")
    
    # Проверка разрешённых типов
    if mime_type not in Config.ALLOWED_MIME_TYPES:
        raise ValueError(
            f"Неподдерживаемый тип файла: {mime_type}. "
            f"Разрешены: {', '.join(Config.ALLOWED_MIME_TYPES)}"
        )
    
    return mime_type