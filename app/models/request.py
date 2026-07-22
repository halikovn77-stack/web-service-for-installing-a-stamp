"""
Модуль с Pydantic-моделями для валидации входящих параметров штампа
Используется как для API, так и для веб-формы
"""


from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum


class PositionEnum(str, Enum):
    """
    Перечисление допустимых позиций штампа на документе
    Значения соответствуют строкам, которые передаются в запросе
    """
    TOP_LEFT = "top-left"
    TOP_CENTER = "top-center"
    TOP_RIGHT = "top-right"
    CENTER = "center"
    CENTER_LEFT = "center-left"
    CENTER_RIGHT = "center-right"
    BOTTOM_LEFT = "bottom-left"
    BOTTOM_CENTER = "bottom-center"
    BOTTOM_RIGHT = "bottom-right"


class StampRequest(BaseModel):
    """
    Модель запроса на нанесение штампа
    Все поля проходят валидацию автоматически
    """
    # ===== Обязательные поля =====
    text: str = Field(..., min_length=1, max_length=500, description="Текст штампа")
    color: str = Field(..., pattern=r'^#[0-9a-fA-F]{6}$', description="Цвет в формате HEX")
    position: PositionEnum = Field(..., description="Позиция штампа")
    font_size: int = Field(..., ge=8, le=200, description="Размер шрифта в пунктах")

    # ===== Необязательные поля (со значениями по умолчанию) =====
    opacity: float = Field(default=1.0, ge=0.0, le=1.0, description="Прозрачность (0..1)")
    margin: int = Field(default=10, ge=0, le=500, description="Отступ от края в пикселях")
    rotation: int = Field(default=0, ge=-360, le=360, description="Угол поворота в градусах")
    show_border: bool = Field(default=False, description="Показывать рамку вокруг текста")
    border_thickness: int = Field(default=1, ge=1, le=20, description="Толщина рамки")
    text_padding: int = Field(default=5, ge=0, le=50, description="Отступ текста от рамки")
    border_color: Optional[str] = Field(
        None, 
        pattern=r'^#[0-9a-fA-F]{6}$', 
        description="Цвет рамки (если не указан, используется цвет текста)"
    )
    include_datetime: bool = Field(default=False, description="Добавлять дату/время")


    # ===== Валидаторы =====
    @field_validator('border_color', mode='before')
    @classmethod
    def empty_string_to_none(cls, v):
        """Преобразуем пустую строку в None, чтобы использовать цвет текста"""
        if v == '':
            return None
        return v


    @field_validator('border_color')
    @classmethod
    def set_default_border_color(cls, v, info):
        """Если рамка включена и цвет не задан – используем цвет текста"""
        if v is None and info.data.get('show_border'):
            return info.data.get('color')
        return v