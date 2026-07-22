"""
API-эндпоинты для нанесения штампа и предпросмотра
"""


from flask import Blueprint, request, jsonify, send_file
import io
from app.models.request import StampRequest
from app.services.stamp_service import StampService
from app.middleware.auth import require_token
from app.middleware.logging import log_request
from app.utils.logger import logger
from app.utils.validators import validate_file
from PIL import Image


api_bp = Blueprint('api', __name__)
stamp_service = StampService()


# Проверка работоспособности сервиса
@api_bp.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200


@api_bp.route('/api/stamp', methods=['POST'])
@require_token
@log_request
def apply_stamp():
    """
    Основной эндпоинт для нанесения штампа
    Принимает multipart/form-data с файлом и параметрами
    Возвращает обработанный файл для скачивания
    """
    try:
        # Проверяем наличие файла
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "Файл не передан"}), 400
        file = request.files['file']
        file_data = file.read()

        # Парсим параметры из form-data и преобразуем типы
        form = request.form.to_dict()
        # Числовые поля
        for key in ['font_size','margin','rotation','border_thickness','text_padding']:
            if key in form:
                form[key] = int(form[key])
        for key in ['opacity']:
            if key in form:
                form[key] = float(form[key])
        for key in ['show_border','include_datetime']:
            if key in form:
                form[key] = form[key].lower() == 'true'

        params = StampRequest(**form)
        result_data = stamp_service.process(file_data, params)

        mime = validate_file(result_data)
        return send_file(
            io.BytesIO(result_data),
            mimetype=mime,
            as_attachment=True,
            download_name=f'stamped_{file.filename}'
        )
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


# ===== ЭНДПОИНТ ДЛЯ ПРЕДПРОСМОТРА =====
@api_bp.route('/api/preview', methods=['POST'])
@require_token
@log_request
def preview_stamp():
    """
    Эндпоинт для генерации предпросмотра
    Возвращает уменьшенное изображение с наложенным штампом (PNG)
    Используется на веб-странице для реального времени
    """
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "Файл не передан"}), 400
        file = request.files['file']
        file_data = file.read()

        form = request.form.to_dict()
        for key in ['font_size','margin','rotation','border_thickness','text_padding']:
            if key in form:
                form[key] = int(form[key])
        for key in ['opacity']:
            if key in form:
                form[key] = float(form[key])
        for key in ['show_border','include_datetime']:
            if key in form:
                form[key] = form[key].lower() == 'true'

        params = StampRequest(**form)

        # Генерируем превью (уменьшенное изображение)
        preview_data = stamp_service.preview(file_data, params, max_size=800)

        return send_file(
            io.BytesIO(preview_data),
            mimetype='image/png',
            as_attachment=False
        )
    except Exception as e:
        logger.error(f"Preview error: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500