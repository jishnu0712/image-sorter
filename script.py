import os
import shutil
from datetime import datetime
from pathlib import Path
from PIL import Image, ExifTags
import pyheif
import io

# 🔧 Set your source and destination paths here
SOURCE_DIR = Path("./")
DESTINATION_DIR = Path("./organized")

# Supported file extensions
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.dng', '.heif'}
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv'}
MEDIA_EXTS = IMAGE_EXTS.union(VIDEO_EXTS)

def get_media_date(file_path):
    ext = file_path.suffix.lower()
    try:
        if ext in IMAGE_EXTS:
            if ext == '.heif':
                heif_file = pyheif.read(file_path)
                for metadata in heif_file.metadata or []:
                    if metadata['type'] == 'Exif':
                        img = Image.open(io.BytesIO(metadata['data']))
                        exif_data = img._getexif()
                        break
            else:
                img = Image.open(file_path)
                exif_data = img._getexif()

            if exif_data:
                for tag, value in exif_data.items():
                    decoded = ExifTags.TAGS.get(tag, tag)
                    if decoded in ['DateTimeOriginal', 'DateTime']:
                        return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
    except Exception as e:
        print(f"[WARN] EXIF read error for {file_path.name}: {e}")

    # Fallback: file's modified time
    ts = file_path.stat().st_mtime
    return datetime.fromtimestamp(ts)

def move_file_to_date_folder(file_path, dest_root):
    date = get_media_date(file_path)
    year = str(date.year)
    month = f"{date.month:02}"

    dest_folder = dest_root / year / month
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest_path = dest_folder / file_path.name

    # Avoid overwrite
    if dest_path.exists():
        dest_path = dest_folder / f"{date.strftime('%Y%m%d_%H%M%S')}_{file_path.name}"

    shutil.move(str(file_path), str(dest_path))
    print(f"Moved: {file_path} -> {dest_path}")

def organize_media(source_dir, destination_dir):
    for file in source_dir.rglob("*"):
        if file.is_file() and file.suffix.lower() in MEDIA_EXTS:
            move_file_to_date_folder(file, destination_dir)

if __name__ == "__main__":
    organize_media(SOURCE_DIR, DESTINATION_DIR)
