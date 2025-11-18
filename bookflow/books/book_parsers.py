from bs4 import BeautifulSoup
import chardet
from pathlib import Path
from PIL import Image
import io
import base64


def parse_fb2(fb2_path):
    try:
        with open(fb2_path, 'rb') as f:
            raw_data = f.read()
            encoding = chardet.detect(raw_data)['encoding'] or 'utf-8'

        with open(fb2_path, 'r', encoding=encoding, errors='ignore') as f:
            content = f.read()

        soup = BeautifulSoup(content, 'xml')

        title_tag = soup.find('book-title')
        author_tag = soup.find('author')
        description_tag = soup.find('annotation')

        metadata = {
            'title': title_tag.get_text().strip() if title_tag else Path(fb2_path).stem,
            'author': 'Неизвестный автор',
            'description': '',
            'chapters': [],
            'cover_image': None
        }

        if author_tag:
            first_name = author_tag.find('first-name')
            last_name = author_tag.find('last-name')
            if first_name and last_name:
                metadata['author'] = f"{first_name.get_text().strip()} {last_name.get_text().strip()}"
            elif author_tag.get_text().strip():
                metadata['author'] = author_tag.get_text().strip()

        if description_tag:
            metadata['description'] = description_tag.get_text().strip()[:1000]

        metadata['cover_image'] = extract_fb2_cover(soup, fb2_path)
        metadata['chapters'] = extract_fb2_chapters(soup)

        return metadata

    except Exception as e:
        return None


def extract_fb2_cover(soup, fb2_path):
    try:
        coverpages = soup.find_all('coverpage')

        for coverpage in coverpages:
            images = coverpage.find_all('image')

            for img in images:
                href = (img.get('l:href') or
                        img.get('href') or
                        img.get('xlink:href'))

                if href and href.startswith('#'):
                    image_id = href[1:]
                    binaries = soup.find_all('binary', id=image_id)

                    for binary in binaries:
                        try:
                            image_data = base64.b64decode(binary.get_text().strip())

                            if validate_image_data(image_data):
                                if len(binaries) > 1:
                                    best_image = image_data
                                    best_size = len(image_data)

                                    for other_binary in binaries:
                                        if other_binary != binary:
                                            try:
                                                other_data = base64.b64decode(other_binary.get_text().strip())
                                                if len(other_data) > best_size and validate_image_data(other_data):
                                                    best_image = other_data
                                                    best_size = len(other_data)
                                            except:
                                                continue

                                    return best_image

                                return image_data

                        except Exception:
                            continue

        all_binaries = soup.find_all('binary')
        image_candidates = []

        for binary in all_binaries:
            binary_id = binary.get('id', '')
            content_type = binary.get('content-type', '').lower()

            if content_type.startswith('image/'):
                try:
                    image_data = base64.b64decode(binary.get_text().strip())

                    if validate_image_data(image_data):
                        candidate = {
                            'id': binary_id,
                            'data': image_data,
                            'size': len(image_data),
                            'is_cover': any(keyword in binary_id.lower() for keyword in ['cover', 'title', 'oblozhka'])
                        }
                        image_candidates.append(candidate)

                except Exception:
                    continue

        if image_candidates:
            cover_candidates = [c for c in image_candidates if c['is_cover']]
            if cover_candidates:
                best_cover = max(cover_candidates, key=lambda x: x['size'])
                return best_cover['data']

            large_images = [c for c in image_candidates if c['size'] > 50000]
            if large_images:
                best_large = max(large_images, key=lambda x: x['size'])
                return best_large['data']

            if image_candidates:
                first_image = image_candidates[0]
                return first_image['data']

        return None

    except Exception:
        return None


def extract_fb2_chapters(soup):
    chapters = []

    try:
        sections = soup.find_all('section')

        for i, section in enumerate(sections):
            title_tag = section.find('title')
            title_parts = []

            if title_tag:
                for elem in title_tag.find_all(['p', 'emphasis', 'strong']):
                    title_parts.append(elem.get_text().strip())

                if not title_parts:
                    title_parts.append(title_tag.get_text().strip())

            if title_parts:
                chapter_title = ' '.join(title_parts)
            else:
                chapter_title = f"Глава {i + 1}"

            content_parts = []
            for p in section.find_all('p'):
                text = p.get_text().strip()
                if text and len(text) > 10:
                    content_parts.append(text)

            if content_parts:
                chapter_content = '\n\n'.join(content_parts)

                chapters.append({
                    'title': chapter_title[:200],
                    'content': chapter_content[:100000]
                })

        if not chapters:
            body = soup.find('body')
            if body:
                content = body.get_text().strip()
                if content:
                    chapters.append({
                        'title': 'Содержание',
                        'content': content[:100000]
                    })

        return chapters

    except Exception:
        return []


def validate_image_data(image_data):
    if not image_data or len(image_data) < 1000:
        return False

    try:
        image = Image.open(io.BytesIO(image_data))
        return image.format in ['JPEG', 'PNG', 'GIF', 'BMP']
    except:
        return False


def save_cover_image(cover_data, book_title):
    if not cover_data:
        return None

    try:
        image_data = io.BytesIO(cover_data)

        try:
            image = Image.open(image_data)
        except Exception:
            return None

        if image.mode != 'RGB':
            image = image.convert('RGB')

        max_size = (600, 800)
        if image.size[0] > max_size[0] or image.size[1] > max_size[1]:
            image.thumbnail(max_size, Image.Resampling.LANCZOS)

        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=85)

        from django.core.files.base import ContentFile

        safe_title = "".join(c for c in book_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        file_name = f"{safe_title}_cover.jpg"

        file_content = ContentFile(buffer.getvalue(), name=file_name)
        return file_content

    except Exception:
        return None