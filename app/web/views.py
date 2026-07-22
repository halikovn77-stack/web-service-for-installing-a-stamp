"""
Веб-интерфейс: отдаёт HTML-страницу с формой и предпросмотром
"""

from flask import Blueprint, render_template


# Blueprint для веб-интерфейса
web_bp = Blueprint('web', __name__)

@web_bp.route('/')
def index():
    """Главная страница с формой."""
    return render_template("index.html")