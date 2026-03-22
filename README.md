# image-sorter

Organize photos and videos into `YYYY/MM` folders using EXIF capture date when available (images), or file modification time as a fallback. Supported extensions include common image formats (JPEG, PNG, DNG, HEIF) and video containers (MP4, MOV, AVI, MKV).

## Setup

```bash
pip install -r requirements.txt
```

## GUI

Pick source and destination folders, then run **Organize**:

```bash
python gui.py
```

Progress and per-file moves appear in the log area. The UI runs sorting on a background thread so the window stays responsive.

## Command line

```bash
python script.py --source /path/to/photos --dest /path/to/output
```

Defaults match the previous behavior: source `./`, destination `./organized`.

## Behavior notes

- **DateTimeOriginal** is preferred over **DateTime** in EXIF when both are present.
- Files already under the destination tree are skipped when scanning the source tree (so output is not re-processed when the destination lives inside the source folder).
- Name collisions in the same month folder get a timestamp prefix before the original filename.
