"""
Модуль для обработки PDF: наложение штампа с поддержкой кириллицы и поворота
Использует pypdf для чтения/записи PDF и reportlab для создания страницы со штампом
"""


import io
import tempfile
import os
import platform
from datetime import datetime
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from app.utils.logger import logger
import fitz  # PyMuPDF для конвертации PDF в изображение (предпросмотр)


class PDFProcessor:
    """
    Класс для нанесения штампа на PDF-документы
    Поддерживает все параметры штампа
    """

    # Кэширование зарегистрированного шрифта (чтобы не регистрировать повторно)
    _font_registered = False
    _font_name = None


    def _register_font(self):
        """Регистрирует шрифт с поддержкой кириллицы"""
        if PDFProcessor._font_registered:
            return PDFProcessor._font_name

        font_paths = []
        system = platform.system()
        if system == 'Windows':
            fonts_dir = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
            font_paths = [
                os.path.join(fonts_dir, 'arial.ttf'),
                os.path.join(fonts_dir, 'times.ttf'),
                os.path.join(fonts_dir, 'calibri.ttf'),
                os.path.join(fonts_dir, 'tahoma.ttf'),
            ]
        elif system == 'Darwin':
            font_paths = [
                '/System/Library/Fonts/Helvetica.ttf',
                '/System/Library/Fonts/Arial.ttf',
                '/Library/Fonts/Arial.ttf',
            ]
        else:
            font_paths = [
                '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
                '/usr/share/fonts/truetype/arial/arial.ttf',
            ]

        for path in font_paths:
            try:
                if os.path.exists(path):
                    pdfmetrics.registerFont(TTFont('CustomFont', path))
                    PDFProcessor._font_name = 'CustomFont'
                    PDFProcessor._font_registered = True
                    logger.info(f"Зарегистрирован шрифт для PDF: {path}")
                    return PDFProcessor._font_name
            except Exception as e:
                logger.warning(f"Не удалось зарегистрировать шрифт {path}: {e}")
                continue

        PDFProcessor._font_name = 'Helvetica'
        PDFProcessor._font_registered = True
        logger.warning("Шрифт с поддержкой кириллицы не найден, используется Helvetica")
        return PDFProcessor._font_name


    def apply_stamp(self, pdf_data, params):
        """
        Основной метод: принимает байты PDF и параметры штампа,
        возвращает байты обработанного PDF
        """

        temp_input = None
        try:
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                tmp.write(pdf_data)
                temp_input = tmp.name

            reader = PdfReader(temp_input)
            writer = PdfWriter()

            for page in reader.pages:
                stamp_page = self._create_stamp_page(page, params)
                page.merge_page(stamp_page)
                writer.add_page(page)

            output = io.BytesIO()
            writer.write(output)
            return output.getvalue()
        except Exception as e:
            logger.error(f"PDF error: {e}", exc_info=True)
            raise
        finally:
            if temp_input and os.path.exists(temp_input):
                os.unlink(temp_input)


    def _create_stamp_page(self, page, params):
        """
        Создаёт отдельную PDF-страницу со штампом, которую затем накладываем на страницу документа
        Возвращает объект страницы pypdf
        """
        font_name = self._register_font()

        packet = io.BytesIO()
        pw = float(page.mediabox.width)
        ph = float(page.mediabox.height)
        c = canvas.Canvas(packet, pagesize=(pw, ph))

        # Текст с датой (если включена)
        text = params.text
        if params.include_datetime:
            text += f"\n{datetime.now().strftime('%Y-%m-%d %H:%M')}"

        lines = text.split('\n')
        font_size = params.font_size

        # Рассчитываем размеры текста
        # Ширина самой длинной строки
        max_width = 0
        for line in lines:
            w = c.stringWidth(line, font_name, font_size)
            if w > max_width:
                max_width = w

        # Высота строки = font_size (приблизительно), межстрочный интервал = 2pt
        line_spacing = 2
        # Общая высота блока = сумма высот строк + интервалы
        if len(lines) == 1:
            total_height = font_size
        else:
            total_height = len(lines) * font_size + (len(lines) - 1) * line_spacing

        # Преобразуем цвет
        r, g, b = tuple(int(params.color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        c.setFillColorRGB(r/255, g/255, b/255, params.opacity)
        c.setFont(font_name, font_size)

        # Позиционирование
        margin = params.margin
        pos = params.position.value

        if 'left' in pos:
            x = margin
        elif 'right' in pos:
            x = pw - max_width - margin
        else:
            x = (pw - max_width) // 2

        if 'top' in pos:
            y = ph - margin - total_height
        elif 'bottom' in pos:
            y = margin
        else:
            y = (ph - total_height) // 2

        # Рисуем строки снизу вверх
        for idx, line in enumerate(lines):
            # Строка с индексом idx (0 - самая верхняя) будет на высоте y + total_height - (idx+1)*font_size - idx*line_spacing
            # Но проще рисовать снизу: нижняя строка (idx = len(lines)-1) на уровне y
            row_from_bottom = len(lines) - 1 - idx
            y_line = y + row_from_bottom * (font_size + line_spacing)

            if params.rotation != 0:
                c.saveState()
                c.translate(x + max_width/2, y + total_height/2)
                c.rotate(params.rotation)
                # Рисуем строку относительно центра блока
                c.drawString(-max_width/2, -total_height/2 + row_from_bottom * (font_size + line_spacing), line)
                c.restoreState()
            else:
                c.drawString(x, y_line, line)

        # Рамка (если включена)
        if params.show_border:
            if params.border_color:
                br, bg, bb = tuple(int(params.border_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
                c.setStrokeColorRGB(br/255, bg/255, bb/255, params.opacity)
            else:
                c.setStrokeColorRGB(r/255, g/255, b/255, params.opacity)
            c.setLineWidth(params.border_thickness)
            pad = params.text_padding
            if params.rotation != 0:
                c.saveState()
                c.translate(x + max_width/2, y + total_height/2)
                c.rotate(params.rotation)
                c.rect(-max_width/2 - pad, -total_height/2 - pad, max_width + 2*pad, total_height + 2*pad)
                c.restoreState()
            else:
                c.rect(x - pad, y - pad, max_width + 2*pad, total_height + 2*pad)

        c.save()
        packet.seek(0)
        stamp_reader = PdfReader(packet)
        return stamp_reader.pages[0]


    def convert_first_page_to_image(self, pdf_data, dpi=150):
        """
        Конвертирует первую страницу PDF в изображение PNG (байты)
        Используется для предпросмотра (эндпоинт /api/preview)
        """
        try:
            doc = fitz.open(stream=pdf_data, filetype="pdf")
            if len(doc) == 0:
                raise ValueError("PDF не содержит страниц")
            page = doc[0]
            mat = fitz.Matrix(dpi/72, dpi/72)
            pix = page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)
            img_data = pix.tobytes("png")
            doc.close()
            return img_data
        except Exception as e:
            logger.error(f"Ошибка конвертации PDF в изображение: {e}", exc_info=True)
            raise