"""
Сервисный слой: определяет тип файла и вызывает соответствующий процессор
"""


from app.processors.image_processor import ImageProcessor
from app.processors.pdf_processor import PDFProcessor
from app.utils.validators import validate_file
from app.utils.logger import logger


class StampService:
    """
    Основной сервис, который:
    1. Валидирует файл
    2. Определяет MIME-тип
    3. Вызывает нужный процессор (ImageProcessor или PDFProcessor)
    """

    def __init__(self):
        self.image_processor = ImageProcessor()
        self.pdf_processor = PDFProcessor()


    def process(self, file_data, params):
        """
        Обработка файла (нанесение штампа)
        Возвращает байты обработанного файла
        """
        
        file_type = validate_file(file_data)
        logger.info(f"Processing file type: {file_type}")
        if file_type.startswith('image/'):
            return self.image_processor.apply_stamp(file_data, params)
        elif file_type == 'application/pdf':
            return self.pdf_processor.apply_stamp(file_data, params)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")


    def preview(self, file_data, params, max_size=800):
        """
        Генерация предпросмотра (уменьшенное изображение с наложенным штампом)
        Для PDF конвертирует первую страницу в изображение
        """

        file_type = validate_file(file_data)
        logger.info(f"Generating preview for: {file_type}")

        if file_type.startswith('image/'):
            return self.image_processor.apply_stamp_preview(file_data, params, max_size)
        elif file_type == 'application/pdf':
            # 1. Конвертируем первую страницу PDF в изображение
            image_data = self.pdf_processor.convert_first_page_to_image(file_data)
            # 2. Применяем штамп как к обычному изображению (используем image_processor)
            return self.image_processor.apply_stamp_preview(image_data, params, max_size)
        else:
            raise ValueError("Unsupported file type")