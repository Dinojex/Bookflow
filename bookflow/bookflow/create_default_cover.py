from PIL import Image, ImageDraw, ImageFont
import os


def create_default_cover():
    # Создаем изображение 400x600
    width, height = 400, 600
    image = Image.new('RGB', (width, height), color=(50, 50, 80))
    draw = ImageDraw.Draw(image)

    # Добавляем текст
    try:
        # Пробуем использовать системный шрифт
        font_large = ImageFont.truetype("arial.ttf", 36)
        font_small = ImageFont.truetype("arial.ttf", 18)
    except:
        # Если шрифт не найден, используем стандартный
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Рисуем заголовок
    title = "BookFlow"
    author = "Цифровая библиотека"

    # Вычисляем позиции для центрирования текста
    title_bbox = draw.textbbox((0, 0), title, font=font_large)
    title_width = title_bbox[2] - title_bbox[0]
    title_height = title_bbox[3] - title_bbox[1]

    author_bbox = draw.textbbox((0, 0), author, font=font_small)
    author_width = author_bbox[2] - author_bbox[0]

    # Рисуем текст
    draw.text(((width - title_width) // 2, height // 2 - 30), title, fill=(255, 255, 255), font=font_large)
    draw.text(((width - author_width) // 2, height // 2 + 30), author, fill=(200, 200, 200), font=font_small)

    # Сохраняем
    media_dir = "../media/book_covers"
    os.makedirs(media_dir, exist_ok=True)
    cover_path = os.path.join(media_dir, "default_cover.jpg")
    image.save(cover_path, "JPEG", quality=85)

    print(f"Создана дефолтная обложка: {cover_path}")


if __name__ == "__main__":
    create_default_cover()