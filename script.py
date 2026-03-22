import argparse
import shutil
from datetime import datetime
from pathlib import Path
from PIL import Image, ExifTags
import pyheif
import io

# Default paths when run as CLI without arguments
SOURCE_DIR = Path("./")
DESTINATION_DIR = Path("./organized")

# Supported file extensions
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.dng', '.heif'}
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv'}
MEDIA_EXTS = IMAGE_EXTS.union(VIDEO_EXTS)


def _parse_exif_datetime_str(value):
    if not isinstance(value, str):
        return None
    s = value.strip().split("\x00")[0]
    for fmt in ("%Y:%m:%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            if len(s) >= 19:
                return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


def _date_from_exif(exif_data):
    if not exif_data:
        return None
    dt_original = None
    dt_fallback = None
    for tag, value in exif_data.items():
        decoded = ExifTags.TAGS.get(tag, tag)
        if decoded == "DateTimeOriginal":
            dt_original = _parse_exif_datetime_str(value)
        elif decoded == "DateTime":
            parsed = _parse_exif_datetime_str(value)
            if parsed is not None:
                dt_fallback = parsed
    if dt_original:
        return dt_original
    return dt_fallback


def _open_exif_dict(img):
    if hasattr(img, "getexif"):
        return img.getexif()
    return img._getexif()


def get_media_date(file_path):
    ext = file_path.suffix.lower()
    try:
        if ext in IMAGE_EXTS:
            exif_data = None
            if ext == '.heif':
                heif_file = pyheif.read(file_path)
                for metadata in heif_file.metadata or []:
                    if metadata['type'] == 'Exif':
                        img = Image.open(io.BytesIO(metadata['data']))
                        exif_data = _open_exif_dict(img)
                        break
                if exif_data is None:
                    try:
                        img = Image.open(file_path)
                        exif_data = _open_exif_dict(img)
                    except Exception:
                        exif_data = None
            else:
                img = Image.open(file_path)
                exif_data = _open_exif_dict(img)

            parsed = _date_from_exif(exif_data)
            if parsed:
                return parsed
    except Exception as e:
        print(f"[WARN] EXIF read error for {file_path.name}: {e}")

    ts = file_path.stat().st_mtime
    return datetime.fromtimestamp(ts)


def _is_under_or_equal(path: Path, root: Path) -> bool:
    path = path.resolve()
    root = root.resolve()
    return path == root or root in path.parents


def move_file_to_date_folder(file_path, dest_root, log=print):
    date = get_media_date(file_path)
    year = str(date.year)
    month = f"{date.month:02}"

    dest_folder = dest_root / year / month
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest_path = dest_folder / file_path.name

    if dest_path.exists():
        dest_path = dest_folder / f"{date.strftime('%Y%m%d_%H%M%S')}_{file_path.name}"

    shutil.move(str(file_path), str(dest_path))
    log(f"Moved: {file_path} -> {dest_path}")


def organize_media(source_dir, destination_dir, log=print):
    source_dir = Path(source_dir)
    destination_dir = Path(destination_dir)
    dest_resolved = destination_dir.resolve()
    for file in source_dir.rglob("*"):
        if not file.is_file():
            continue
        if _is_under_or_equal(file, dest_resolved):
            continue
        if file.suffix.lower() in MEDIA_EXTS:
            move_file_to_date_folder(file, destination_dir, log=log)


def main():
    parser = argparse.ArgumentParser(description="Organize media into YYYY/MM folders by date.")
    parser.add_argument("--source", type=Path, default=SOURCE_DIR, help="Root folder to scan")
    parser.add_argument("--dest", type=Path, default=DESTINATION_DIR, help="Output root folder")
    args = parser.parse_args()
    organize_media(args.source, args.dest)


if __name__ == "__main__":
    main()
