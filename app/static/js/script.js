/**
 * Stamp Service – клиентский скрипт
 * Обеспечивает предпросмотр, отправку формы и скачивание результата.
 */

// ============================================================
// 1. Получение элементов DOM
// ============================================================

const previewImage = document.getElementById('preview-image');
const previewPlaceholder = document.getElementById('preview-placeholder');
const previewInfo = document.getElementById('preview-info');
const resultDiv = document.getElementById('result');

const colorInput = document.getElementById('color');
const borderColorInput = document.getElementById('border_color');
let borderColorManuallyChanged = false;

// ============================================================
// 2. Вспомогательные функции для безопасного получения чисел
// ============================================================

function getSafeInt(id, defaultValue, minValue) {
    const el = document.getElementById(id);
    if (!el) return defaultValue;
    let val = parseInt(el.value);
    if (isNaN(val) || val < minValue) val = defaultValue;
    return val;
}

function getSafeFloat(id, defaultValue, minValue, maxValue) {
    const el = document.getElementById(id);
    if (!el) return defaultValue;
    let val = parseFloat(el.value);
    if (isNaN(val) || val < minValue) val = defaultValue;
    if (val > maxValue) val = maxValue;
    return val;
}

// ============================================================
// 3. Функция обновления предпросмотра
// ============================================================

let previewTimeout = null;

function updatePreview() {
    const fileInput = document.getElementById('file');
    const file = fileInput.files[0];
    if (!file) {
        previewImage.style.display = 'none';
        previewPlaceholder.style.display = 'block';
        previewPlaceholder.textContent = 'Загрузите файл для предпросмотра';
        previewInfo.textContent = 'Файл не выбран';
        return;
    }

    previewPlaceholder.textContent = '⏳ Генерация предпросмотра...';
    previewPlaceholder.style.display = 'block';
    previewImage.style.display = 'none';

    if (previewTimeout) clearTimeout(previewTimeout);
    previewTimeout = setTimeout(() => {
        sendPreviewRequest(file);
    }, 300);
}

// ============================================================
// 4. Отправка запроса на сервер для получения превью
// ============================================================

async function sendPreviewRequest(file) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('text', document.getElementById('text').value);
    formData.append('color', colorInput.value);
    formData.append('position', document.getElementById('position').value);
    formData.append('font_size', getSafeInt('font_size', 24, 8));
    formData.append('opacity', getSafeFloat('opacity', 1.0, 0, 1));
    formData.append('margin', getSafeInt('margin', 10, 0));
    formData.append('rotation', getSafeInt('rotation', 0, -360));
    formData.append('show_border', document.getElementById('show_border').checked);
    // --- КРИТИЧЕСКАЯ ПРОВЕРКА: border_thickness не может быть меньше 1 ---
    const borderThickness = getSafeInt('border_thickness', 2, 1);
    formData.append('border_thickness', borderThickness);
    formData.append('text_padding', getSafeInt('text_padding', 5, 0));
    formData.append('border_color', borderColorInput.value);
    formData.append('include_datetime', document.getElementById('include_datetime').checked);

    const token = document.getElementById('token').value;

    try {
        const response = await fetch('/api/preview', {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + token },
            body: formData
        });

        if (!response.ok) {
            let errMsg = 'Ошибка получения предпросмотра';
            try {
                const errData = await response.json();
                errMsg = errData.error || errMsg;
            } catch (_) {}
            previewPlaceholder.textContent = '❌ ' + errMsg;
            previewPlaceholder.style.display = 'block';
            previewImage.style.display = 'none';
            previewInfo.textContent = 'Ошибка';
            return;
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        previewImage.src = url;
        previewImage.style.display = 'block';
        previewPlaceholder.style.display = 'none';
        previewInfo.textContent = 'Предпросмотр обновлён';
    } catch (error) {
        previewPlaceholder.textContent = '❌ Ошибка сети: ' + error.message;
        previewPlaceholder.style.display = 'block';
        previewImage.style.display = 'none';
        previewInfo.textContent = 'Ошибка';
    }
}

// ============================================================
// 5. Синхронизация цвета рамки с цветом текста
// ============================================================

colorInput.addEventListener('input', function() {
    if (!borderColorManuallyChanged) {
        borderColorInput.value = this.value;
    }
});

borderColorInput.addEventListener('input', function() {
    borderColorManuallyChanged = true;
});

borderColorInput.addEventListener('dblclick', function() {
    borderColorManuallyChanged = false;
    this.value = colorInput.value;
    updatePreview();
});

// ============================================================
// 6. Подписка на события
// ============================================================

document.getElementById('file').addEventListener('change', updatePreview);
document.querySelectorAll('#stamp-form input, #stamp-form select').forEach(el => {
    el.addEventListener('input', updatePreview);
    el.addEventListener('change', updatePreview);
});

document.getElementById('show_border').addEventListener('change', function() {
    const settings = document.getElementById('border-settings');
    if (settings) {
        settings.style.display = this.checked ? 'block' : 'none';
    }
    updatePreview();
});

// ============================================================
// 7. Отправка формы (скачивание)
// ============================================================

document.getElementById('stamp-form').addEventListener('submit', async function(e) {
    e.preventDefault();

    const fileInput = document.getElementById('file');
    const file = fileInput.files[0];
    if (!file) {
        alert('Выберите файл');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);
    formData.append('text', document.getElementById('text').value);
    formData.append('color', colorInput.value);
    formData.append('position', document.getElementById('position').value);
    formData.append('font_size', getSafeInt('font_size', 24, 8));
    formData.append('opacity', getSafeFloat('opacity', 1.0, 0, 1));
    formData.append('margin', getSafeInt('margin', 10, 0));
    formData.append('rotation', getSafeInt('rotation', 0, -360));
    formData.append('show_border', document.getElementById('show_border').checked);
    // --- КРИТИЧЕСКАЯ ПРОВЕРКА: border_thickness не может быть меньше 1 ---
    const borderThickness = getSafeInt('border_thickness', 2, 1);
    formData.append('border_thickness', borderThickness);
    formData.append('text_padding', getSafeInt('text_padding', 5, 0));
    formData.append('border_color', borderColorInput.value);
    formData.append('include_datetime', document.getElementById('include_datetime').checked);

    const token = document.getElementById('token').value;

    resultDiv.innerHTML = `<div class="alert alert-info">⏳ Обработка...</div>`;

    try {
        const response = await fetch('/api/stamp', {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + token },
            body: formData
        });

        if (!response.ok) {
            let errMsg = 'Ошибка сервера';
            try {
                const errData = await response.json();
                errMsg = errData.error || errMsg;
            } catch (_) {}
            resultDiv.innerHTML = `<div class="alert alert-danger">❌ ${errMsg}</div>`;
            return;
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const ext = file.name.includes('.') ? file.name.split('.').pop() : '';
        const baseName = file.name.replace(/\.[^.]+$/, '');
        a.download = `stamped_${baseName}.${ext}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);

        resultDiv.innerHTML = `<div class="alert alert-success">✅ Файл успешно обработан и скачан!</div>`;
    } catch (error) {
        resultDiv.innerHTML = `<div class="alert alert-danger">❌ Ошибка: ${error.message}</div>`;
    }
});

// ============================================================
// 8. Разворачиваемая инструкция
// ============================================================

const instructionsHeader = document.getElementById('instructions-header');
const instructionsBody = document.getElementById('instructions-body');
const instructionsToggle = document.getElementById('instructions-toggle');

if (instructionsHeader) {
    instructionsHeader.addEventListener('click', function() {
        if (instructionsBody.style.display === 'none') {
            instructionsBody.style.display = 'block';
            instructionsToggle.textContent = '▲';
        } else {
            instructionsBody.style.display = 'none';
            instructionsToggle.textContent = '▼';
        }
    });
}

// ============================================================
// 9. Инициализация
// ============================================================

borderColorInput.value = colorInput.value;
borderColorManuallyChanged = false;
updatePreview();