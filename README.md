# Photo EXIF Sort

Автоматическая сортировка фотографий и видео по датам и геолокации на основе EXIF данных.

## Описание

Этот проект предоставляет два варианта реализации (PHP и Python) для организации фотографий и видео:

- Сортировка по дате съемки (из EXIF данных или времени модификации файла)
- Геокодирование GPS координат через Yandex Maps API
- Кэширование результатов геокодирования в MySQL базе данных
- Организация файлов в структуру папок: Год/Месяц/День-Локация/

## Версии

### PHP версия
Оригинальная версия на PHP. Требует PHP с расширением EXIF и MySQL.

### Python версия ⭐ (рекомендуется)
Более универсальная версия на Python 3. Работает на большинстве систем без дополнительной настройки.

---

# Установка и использование Python версии

## Требования

- Python 3.7 или выше
- MySQL/MariaDB (опционально, для кэширования геокодирования)
- Yandex Maps API ключ (бесплатный)

## Установка

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/vseznaut/photo-exif-sort.git
cd photo-exif-sort
```

### 2. Установите зависимости

```bash
pip install -r requirements.txt
```

Или установите пакеты вручную:

```bash
pip install Pillow requests mysql-connector-python
```

### 3. Настройте конфигурацию

Отредактируйте файл `config.py`:

```python
# Пути к папкам
PATHS = {
    'photos.unsorted': '/path/to/unsorted',  # Исходная папка с фото
    'photos.exif': '/path/to/photos/photos_exif',  # Фото с EXIF
    'photos.no.exif': '/path/to/photos/photos_no_exif',  # Фото без EXIF
    'photos.raw': '/path/to/photos/photos_raw',  # RAW файлы
    'video': '/path/to/video',  # Видео
}

# Настройки базы данных (опционально)
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'your_password',
    'database': 'geo',
}

# API ключ Yandex Maps
YANDEX_API_KEY = 'your_api_key_here'
```

### 4. Получите API ключ Yandex Maps

1. Перейдите на https://developer.tech.yandex.ru/
2. Зарегистрируйтесь и создайте новое приложение
3. Получите API ключ для Geocoder API
4. Вставьте ключ в `config.py`

### 5. Создайте базу данных (опционально)

Если хотите использовать кэширование геокодирования:

```sql
CREATE DATABASE geo;
USE geo;

CREATE TABLE data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    latA DECIMAL(15,6),
    lonA DECIMAL(15,6),
    address VARCHAR(500),
    response TEXT,
    INDEX idx_coords (latA, lonA)
);
```

## Использование

### Запуск скрипта

```bash
python photo_sort.py
```

Скрипт будет:
1. Сканировать папку `photos.unsorted`
2. Читать EXIF данные из каждого файла
3. Определять дату съемки
4. Геокодировать GPS координаты (если есть)
5. Перемещать файлы в соответствующие папки

### Структура папок

Файлы будут организованы следующим образом:

```
photos_exif/
├── Year2023/
│   ├── 2023-01-January/
│   │   ├── 2023-01-15-Москва-Россия/
│   │   │   ├── 2023-01-15-14-30-45-00.jpg
│   │   │   └── 2023-01-15-14-30-46-00.jpg
│   │   └── 2023-01-20/
│   │       └── 2023-01-20-10-15-30-00.jpg
│   └── 2023-12-December/
│       └── ...
└── Year2024/
    └── ...
```

## Поддерживаемые форматы

### Фотографии
- JPG, JPEG
- PNG
- RAW форматы: PSD, TIFF, TIF

### Видео
- MOV, MP4, AVI
- MTS, MPG, M4V
- M2T, VOB, LRV
- 3GP, WAV

## Преимущества Python версии

✅ Не требует установки PHP
✅ Работает на Linux, macOS, Windows
✅ Простая установка через pip
✅ Лучшая обработка ошибок
✅ Более читаемый код
✅ Легко расширяется и модифицируется

---

# PHP версия (оригинальная)

## Требования

- PHP 7.4+ с расширением EXIF
- MySQL/MariaDB
- Apache/Nginx (опционально)

## Установка

1. Установите зависимости PHP
2. Настройте `config/config.php`
3. Создайте базу данных (см. SQL выше)
4. Запустите через браузер или CLI:

```bash
php index.php
```

---

## Структура проекта

```
photo-exif-sort/
├── config.py              # Конфигурация Python
├── photo_sort.py          # Главный скрипт Python
├── db.py                  # Работа с базой данных
├── geo.py                 # Геокодирование
├── files.py               # Обработка файлов
├── requirements.txt       # Зависимости Python
│
├── index.php             # Главный скрипт PHP
├── config/
│   └── config.php        # Конфигурация PHP
└── classes/
    ├── class.db.php      # База данных PHP
    ├── class.geo.php     # Геокодирование PHP
    └── class.files.php   # Обработка файлов PHP
```

## Troubleshooting

### Ошибка подключения к базе данных
Скрипт продолжит работу без кэширования, но будет делать больше API запросов.

### Превышен лимит API запросов
По умолчанию установлен лимит 3000 запросов. Измените `MAX_API_QUERIES` в `config.py`.

### Проблемы с правами доступа
Убедитесь, что у Python есть права на чтение исходной папки и запись в целевые папки.

## Лицензия

MIT

## Автор

vseznaut
