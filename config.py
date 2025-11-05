"""
Configuration file for photo sorting application
"""

# Paths configuration
PATHS = {
    'photos.unsorted': '/path/to/unsorted',  # Source folder with unsorted photos
    'photos.exif': '/path/to/photos/photos_exif',  # Photos with EXIF data
    'photos.no.exif': '/path/to/photos/photos_no_exif',  # Photos without EXIF
    'photos.raw': '/path/to/photos/photos_raw',  # RAW files (PSD, TIFF)
    'video': '/path/to/video',  # Video files
}

# Database configuration
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'geo',
}

# Yandex Geocoding API key
# Get your API key from: https://developer.tech.yandex.ru/
YANDEX_API_KEY = 'your_yandex_api_key_here'

# Limits
MAX_API_QUERIES = 3000  # Maximum number of API queries per run
