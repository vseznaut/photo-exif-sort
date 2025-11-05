#!/usr/bin/env python3
"""
Photo and Video Sorting Script

This script organizes photos and videos into folders based on:
- Date taken (from EXIF data or file modification time)
- Location (from GPS EXIF data using Yandex Geocoding API)

Usage:
    python photo_sort.py

Configuration:
    Edit config.py to set your paths and API key
"""

import sys
from db import Db
from files import Files
from geo import Geo
import config


def main():
    """Main function to process and sort photos/videos"""

    print("=" * 60)
    print("Photo/Video Sorting Script")
    print("=" * 60)
    print()

    # Initialize components
    print("Initializing components...")
    files = Files()
    db = Db(config.DB_CONFIG)
    geo = Geo(config.YANDEX_API_KEY, config.MAX_API_QUERIES)

    # Connect to database
    print("Connecting to database...")
    db.connect()
    print()

    # Get list of files to process
    print(f"Scanning directory: {config.PATHS['photos.unsorted']}")
    file_list = files.get_dir_contents(config.PATHS['photos.unsorted'])

    # Filter out directories, keep only files
    file_list = [f for f in file_list if not f.endswith(config.PATHS['photos.unsorted'])]

    print(f"Found {len(file_list)} files to process")
    print()

    # Process each file
    processed = 0
    errors = 0

    for idx, filename in enumerate(file_list, 1):
        try:
            print(f"[{idx}/{len(file_list)}] Processing: {filename}")
            files.move_image_file(filename, db, geo, config.PATHS)
            processed += 1
        except KeyboardInterrupt:
            print("\n\nProcess interrupted by user")
            break
        except Exception as e:
            print(f"ERROR processing {filename}: {e}")
            errors += 1

        print()

    # Close database connection
    db.close()

    # Print summary
    print()
    print("=" * 60)
    print("Processing Complete!")
    print("=" * 60)
    print(f"Files processed: {processed}")
    print(f"Errors: {errors}")
    print(f"API queries made: {geo.count}")
    print()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nFatal error: {e}")
        sys.exit(1)
