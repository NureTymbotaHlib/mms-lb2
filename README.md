# ЛБ 2, Мультимедіа-системи: комп'ютерний зір з ImageAI

Класифікація зображень (ResNet50), виявлення об'єктів на фото та відео (YOLOv3).

## Запуск (Windows, Python 3.7.9 x64)

`start.bat` створює `.venv`, встановлює бібліотеки, завантажує моделі та виконує всі програми.

| Файл | Призначення |
|---|---|
| `1_classification.py` | класифікація зображення |
| `2_detection.py` | об'єкти на фото, `CustomObjects` |
| `3_video.py`, `video_rgb.py` | обробка відео |
| `compare.py` | порівняння параметрів |

Результати: `output/`, `results/`, звіт: `report/`.
Фото та відео взято з репозиторію [ImageAI](https://github.com/OlafenwaMoses/ImageAI).
