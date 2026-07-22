"""
Модуль для обработки изображений: наложение штампа с поворотом, рамкой и кириллицей
"""


import io
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
from app.utils.helpers import hex_to_rgba
from app.utils.logger import logger
import os, platform


class ImageProcessor:
    """
    Класс для нанесения штампа на изображения
    Поддерживает все параметры штампа: текст, цвет, размер, позицию, поворот, рамку и т.д
    """

    def apply_stamp(self, image_data, params):
        """
        Основной метод: принимает байты изображения и параметры штампа,
        возвращает байты обработанного изображения (PNG)
        """
        try:
            # Открываем изображение и переводим в RGBA
            img = Image.open(io.BytesIO(image_data)).convert('RGBA')

            # Текст с датой
            text = params.text
            if params.include_datetime:
                text += f"\n{datetime.now().strftime('%Y-%m-%d %H:%M')}"

            # Шрифт с поддержкой кириллицы
            font = self._load_font(params.font_size)

            # Временное изображение для измерения текста
            temp = Image.new('RGBA', (1, 1))
            draw = ImageDraw.Draw(temp)
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]

            pad = params.text_padding if params.show_border else 0
            border = params.border_thickness if params.show_border else 0
            extra = pad + border + 20  # запас на поворот

            layer = Image.new('RGBA', (tw + extra * 2, th + extra * 2), (255, 255, 255, 0))
            draw = ImageDraw.Draw(layer)

            color = hex_to_rgba(params.color, params.opacity)
            draw.text((extra, extra), text, fill=color, font=font)

            # Рамка – если включена
            if params.show_border:
                # Если цвет рамки не задан (None или пустая строка) – берём цвет текста
                border_color_hex = params.border_color if params.border_color else params.color
                border_color = hex_to_rgba(border_color_hex, params.opacity)
                x0 = extra - pad
                y0 = extra - pad
                x1 = extra + tw + pad
                y1 = extra + th + pad
                for i in range(border):
                    draw.rectangle(
                        [x0 - i, y0 - i, x1 + i, y1 + i],
                        outline=border_color,
                        width=1
                    )

            # Поворот (если нужен)
            if params.rotation != 0:
                layer = layer.rotate(
                    params.rotation,
                    expand=1,
                    resample=Image.BICUBIC,
                    fillcolor=(255, 255, 255, 0)
                )

            lw, lh = layer.size
            margin = params.margin
            pos = params.position.value

            if 'left' in pos:
                x = margin
            elif 'right' in pos:
                x = img.width - lw - margin
            else:
                x = (img.width - lw) // 2
            if 'top' in pos:
                y = margin
            elif 'bottom' in pos:
                y = img.height - lh - margin
            else:
                y = (img.height - lh) // 2

            img.paste(layer, (x, y), layer)

            output = io.BytesIO()
            img.save(output, format='PNG')
            return output.getvalue()

        except Exception as e:
            logger.error(f"Image processing error: {e}", exc_info=True)
            raise


    # ---- Метод для превью (такая же логика, но с уменьшением) ----
    def apply_stamp_preview(self, image_data, params, max_size=800):
        """
        Генерирует изображение для предпросмотра БЕЗ изменения размера
        Штамп наносится на исходное изображение с теми же параметрами, что и в финальном результате
        Браузер сам масштабирует изображение для отображения
        """
        try:
            # Открываем изображение в исходном размере
            img = Image.open(io.BytesIO(image_data)).convert('RGBA')
            # НЕ уменьшаем изображение и НЕ масштабируем параметры

            # --- Логика нанесения штампа (полностью идентична apply_stamp) ---
            text = params.text
            if params.include_datetime:
                text += f"\n{datetime.now().strftime('%Y-%m-%d %H:%M')}"

            font = self._load_font(params.font_size)
            lines = text.split('\n')
            temp = Image.new('RGBA', (1, 1))
            draw = ImageDraw.Draw(temp)
            max_width = 0
            line_heights = []
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                w = bbox[2] - bbox[0]
                h = bbox[3] - bbox[1]
                max_width = max(max_width, w)
                line_heights.append(h)
            total_height = sum(line_heights) + (len(lines) - 1) * 2

            pad = params.text_padding if params.show_border else 0
            border = params.border_thickness if params.show_border else 0
            extra = pad + border + 20

            layer = Image.new('RGBA', (max_width + extra * 2, total_height + extra * 2), (255, 255, 255, 0))
            draw = ImageDraw.Draw(layer)

            color = hex_to_rgba(params.color, params.opacity)
            y_offset = extra
            for idx, line in enumerate(lines):
                draw.text((extra, y_offset), line, fill=color, font=font)
                y_offset += line_heights[idx] + 2

            if params.show_border:
                border_color_hex = params.border_color if params.border_color else params.color
                border_color = hex_to_rgba(border_color_hex, params.opacity)
                x0 = extra - pad
                y0 = extra - pad
                x1 = extra + max_width + pad
                y1 = extra + total_height + pad
                for i in range(border):
                    draw.rectangle(
                        [x0 - i, y0 - i, x1 + i, y1 + i],
                        outline=border_color,
                        width=1
                    )

            if params.rotation != 0:
                layer = layer.rotate(
                    params.rotation,
                    expand=1,
                    resample=Image.BICUBIC,
                    fillcolor=(255, 255, 255, 0)
                )

            lw, lh = layer.size
            margin = params.margin
            pos = params.position.value
            if 'left' in pos:
                x = margin
            elif 'right' in pos:
                x = img.width - lw - margin
            else:
                x = (img.width - lw) // 2
            if 'top' in pos:
                y = margin
            elif 'bottom' in pos:
                y = img.height - lh - margin
            else:
                y = (img.height - lh) // 2

            img.paste(layer, (x, y), layer)

            output = io.BytesIO()
            img.save(output, format='PNG')
            return output.getvalue()

        except Exception as e:
            logger.error(f"Ошибка генерации предпросмотра: {e}", exc_info=True)
            raise


    def _load_font(self, font_size):
        """
        Загружает системный шрифт с поддержкой кириллицы
        Ищет в стандартных папках в зависимости от ОС
        Если ни один шрифт не найден, возвращает стандартный шрифт PIL (без кириллицы)
        """
        
        system = platform.system()
        font_paths = []
        if system == 'Windows':
            fonts_dir = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
            font_paths = [
                os.path.join(fonts_dir, 'arial.ttf'),
                os.path.join(fonts_dir, 'times.ttf'),
                os.path.join(fonts_dir, 'calibri.ttf'),
                os.path.join(fonts_dir, 'tahoma.ttf'),
            ]
        elif system == 'Darwin':   # macOS
            font_paths = [
                '/System/Library/Fonts/Helvetica.ttf',
                '/System/Library/Fonts/Arial.ttf',
                '/Library/Fonts/Arial.ttf',
            ]
        else:    # Linux и другие
            font_paths = [
                '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
                '/usr/share/fonts/truetype/arial/arial.ttf',
            ]
        for path in font_paths:
            try:
                if os.path.exists(path):
                    return ImageFont.truetype(path, font_size)
            except:
                continue
        logger.warning("Шрифт с поддержкой кириллицы не найден, используется стандартный")
        return ImageFont.load_default()