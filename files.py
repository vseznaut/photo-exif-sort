"""
Files class for organizing and sorting photos and videos by date and location
"""
import os
import shutil
from datetime import datetime
from pathlib import Path
import hashlib
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


class Files:
    """File handler for photo/video organization"""

    # Video file extensions
    VIDEO_EXTENSIONS = {
        'mov', 'mp4', 'mts', 'mpg', 'm4v', 'm2t',
        'vob', 'lrv', '3gp', 'wav', 'avi'
    }

    # RAW file extensions
    RAW_EXTENSIONS = {'psd', 'tiff', 'tif'}

    def __init__(self):
        """Initialize file handler"""
        self.db = None
        self.geo = None
        self.config = None

    def get_dir_contents(self, directory, results=None):
        """
        Recursively get all files in directory

        Args:
            directory: Directory path to scan
            results: List to accumulate results (used in recursion)

        Returns:
            list: List of file paths
        """
        if results is None:
            results = []

        try:
            entries = os.scandir(directory)

            for entry in entries:
                if entry.is_file():
                    results.append(entry.path)
                elif entry.is_dir() and entry.name not in ['.', '..']:
                    self.get_dir_contents(entry.path, results)
                    results.append(entry.path)

            return results
        except PermissionError as e:
            print(f"Permission denied: {directory}")
            return results
        except Exception as e:
            print(f"Error scanning directory {directory}: {e}")
            return results

    def get_exif_data(self, filename):
        """
        Extract EXIF data from image file

        Args:
            filename: Path to image file

        Returns:
            dict or None: EXIF data dictionary or None
        """
        try:
            image = Image.open(filename)
            exif_data = {}

            # Get basic EXIF data
            exif = image.getexif()
            if not exif:
                return None

            # Decode EXIF tags
            for tag_id, value in exif.items():
                tag = TAGS.get(tag_id, tag_id)
                exif_data[tag] = value

            # Get GPS data if available
            if exif.get(34853):  # GPS IFD tag
                gps_data = {}
                for tag_id, value in exif.get_ifd(34853).items():
                    tag = GPSTAGS.get(tag_id, tag_id)
                    gps_data[tag] = value

                exif_data.update(gps_data)

            return exif_data if exif_data else None

        except Exception as e:
            # Not an image or no EXIF data
            return None

    def move_and_touch(self, filename, full_path, dt, is_exif):
        """
        Move file and set modification time

        Args:
            filename: Source file path
            full_path: Destination file path
            dt: Datetime object
            is_exif: Boolean indicating if file has EXIF data
        """
        try:
            # Move file
            shutil.move(filename, full_path)

            # Set file modification time
            timestamp = int(dt.timestamp())
            os.utime(full_path, (timestamp, timestamp))

            # Print status
            if is_exif:
                print(f"EXIF - {full_path}")
            else:
                print(f"NO DATA - {full_path}")

            return True
        except Exception as e:
            print(f"Error moving file {filename}: {e}")
            return False

    def get_unique_filename(self, filename, path, dt, prefix=0):
        """
        Generate unique filename with collision handling

        Args:
            filename: Original filename
            path: Destination directory path
            dt: Datetime object
            prefix: Counter for duplicate files

        Returns:
            str: Unique file path
        """
        # Get file extension
        ext = Path(filename).suffix.lower().lstrip('.')

        # Generate new filename
        new_name = f"{dt.strftime('%Y-%m-%d-%H-%M-%S')}-{prefix:02d}.{ext}"
        full_path = os.path.join(path, new_name)

        # Check if file exists
        if os.path.exists(full_path):
            # Check if files are identical
            if os.path.exists(filename):
                if self.files_are_identical(filename, full_path):
                    print(f"\n<b>{filename} SAME AS {full_path}</b>\n")
                    return full_path
                else:
                    # Try next prefix
                    return self.get_unique_filename(filename, path, dt, prefix + 1)

        return full_path

    def files_are_identical(self, file1, file2):
        """
        Check if two files are identical using MD5 hash

        Args:
            file1: First file path
            file2: Second file path

        Returns:
            bool: True if files are identical
        """
        try:
            hash1 = self.md5_file(file1)
            hash2 = self.md5_file(file2)
            return hash1 == hash2
        except Exception:
            return False

    def md5_file(self, filename):
        """
        Calculate MD5 hash of file

        Args:
            filename: File path

        Returns:
            str: MD5 hash as hex string
        """
        hash_md5 = hashlib.md5()
        with open(filename, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def move_image_file(self, filename, db, geo, config):
        """
        Process and move image/video file to appropriate location

        Args:
            filename: File path to process
            db: Database instance
            geo: Geo instance
            config: Configuration dictionary
        """
        self.db = db
        self.geo = geo
        self.config = config

        # Skip directories
        if os.path.isdir(filename):
            print(f"It's dir {filename}")
            return True

        # Get file info
        path_parts = Path(filename)
        ext = path_parts.suffix.lower().lstrip('.')

        suffix = None
        is_exif = False

        # Determine file type and get datetime
        if ext in self.VIDEO_EXTENSIONS:
            # Video file - use file modification time
            dt = datetime.fromtimestamp(os.path.getmtime(filename))
            start_path = config['video']
            is_exif = False

        elif ext in self.RAW_EXTENSIONS:
            # RAW file - use file modification time
            dt = datetime.fromtimestamp(os.path.getmtime(filename))
            start_path = config['photos.raw']
            is_exif = False

        else:
            # Try to read EXIF data
            exif = self.get_exif_data(filename)

            if exif and 'DateTime' in exif:
                try:
                    # Parse EXIF datetime
                    dt = datetime.strptime(exif['DateTime'], '%Y:%m:%d %H:%M:%S')
                    start_path = config['photos.exif']
                    is_exif = True

                    # Get geolocation if available
                    suffix = geo.get_geo(exif, db)

                except ValueError:
                    # Invalid datetime format
                    dt = datetime.fromtimestamp(os.path.getmtime(filename))
                    start_path = config['photos.no.exif']
                    is_exif = False
            else:
                # No EXIF or no datetime
                dt = datetime.fromtimestamp(os.path.getmtime(filename))
                start_path = config['photos.no.exif']
                is_exif = False

        # Validate datetime object
        if not isinstance(dt, datetime):
            print(f"{filename} - Major problem")
            if exif:
                print(exif)
            return False

        # Create directory structure
        # Year directory
        year_dir = os.path.join(start_path, f"Year{dt.year}")
        os.makedirs(year_dir, exist_ok=True)

        # Month directory
        month_name = dt.strftime('%B')  # Full month name
        month_dir = os.path.join(year_dir, f"{dt.strftime('%Y-%m')}-{month_name}")
        os.makedirs(month_dir, exist_ok=True)

        # Day directory (with location suffix if available)
        if suffix:
            # Clean suffix for directory name
            day_name = f"{dt.strftime('%Y-%m-%d')}-{suffix}"
            day_dir = os.path.join(month_dir, day_name)
        else:
            day_dir = os.path.join(month_dir, dt.strftime('%Y-%m-%d'))

        os.makedirs(day_dir, exist_ok=True)

        # Generate unique filename and move
        full_path = self.get_unique_filename(filename, day_dir, dt, 0)

        # Only move if file doesn't already exist at destination
        if full_path != filename:
            self.move_and_touch(filename, full_path, dt, is_exif)

        return True
