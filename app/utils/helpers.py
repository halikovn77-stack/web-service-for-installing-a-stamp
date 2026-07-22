"""
Вспомогательные функции, используемые в разных частях приложения
"""


def hex_to_rgba(hex_color, opacity):
    """
    Преобразует цвет в формате HEX (#RRGGBB) в кортеж (R, G, B, A)
    с учётом прозрачности (opacity от 0 до 1)
    """
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    a = int(opacity * 255)
    return (r, g, b, a)