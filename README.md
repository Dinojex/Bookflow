# BookFlow 

![Django](https://img.shields.io/badge/Django-4.2-green)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.0-purple)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)

**BookFlow** is a modern web application for managing a personal electronic library with FB2 format support, an intelligent bookmarking system, and reading progress tracking.

### ⚠️ Note:
This is an educational project created for learning purposes. It's a complete working application but unlikely to receive further updates or feature development.

## 📖 About the project

BookFlow allows users to create their own digital library, import books in FB2 format, organize reading with a bookmark system, and track their progress. The application automatically extracts metadata, covers, and chapters from FB2 files, providing a convenient interface for reading.

### 🌟 Key features

- **📚 Import FB2 books** - Automatic extraction of metadata, covers and chapters
- **👤 Personal libraries** - Each user has their own collection of books
- **🔖 Smart bookmarks** - Auto-save progress with chapter binding
- **📊 Reading statistics** - Tracking of read books and goals
- **🎨 Customizable interface** - Adjust fonts for comfortable reading
- **📱 Adaptive design** - Optimal display on all devices

## 🛠 Technology stack

### Backend
- **Python 3.8+** - Main programming language
- **Django 4.2** - Web framework
- **Django ORM** - Working with the database
- **BeautifulSoup4** - Parsing FB2 files
- **Pillow** - Image processing
- **chardet** - Encoding definition

### Frontend
- **HTML5/CSS3** - Markup and styles
- **Bootstrap 5** - UI components
- **JavaScript** - Interactivity
- **Responsive Design** - Adaptive layout

### Database
- **SQLite** - For development (easy to switch to PostgreSQL)

## 🚀 Quick start

### Prerequisites

- Python 3.8 or later
- pip (Python package manager)

### Installation and start-up

1. **Clone the repository**

```bash
git clone https://github.com/your-username/bookflow.git
cd bookflow
```
2. **Create and activate virtual environment**

```bash
python -m venv venv
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Apply database migrations**

```bash
python manage.py migrate
```

5. **Create superuser (optional)**

```bash
python manage.py createsuperuser
```

6. **Start development server**

```bash
python manage.py runserver
```

## 🔧 Configuration
- **DEBUG = True - Development mode (set to False in production)**
- **DATABASES - Database configuration**
- **STATIC_URL & MEDIA_URL - Static and media files setup**
- **ALLOWED_HOSTS - Allowed hostnames**

## 📄 License

**This project is licensed under the MIT License.**

# 🎯 Wishing You Success
**We extend our best wishes for your continued journey in software development. May this project serve as a solid foundation for your future endeavors and inspire further exploration in web technologies.**