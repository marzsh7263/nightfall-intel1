from io import BytesIO
from PIL import Image, ExifTags, UnidentifiedImageError

MAX_BYTES = 8 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "TIFF"}

def inspect_image(data: bytes):
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Image must be between 1 byte and 8 MB")
    try:
        image = Image.open(BytesIO(data))
        image.verify()
        image = Image.open(BytesIO(data))
    except (UnidentifiedImageError, OSError):
        raise ValueError("Unsupported or invalid image")
    if image.format not in ALLOWED_FORMATS:
        raise ValueError("Only JPEG, PNG, WEBP and TIFF are supported")
    exif = image.getexif()
    tags = {}
    for key, value in exif.items():
        name = ExifTags.TAGS.get(key, str(key))
        if name in {"GPSInfo", "MakerNote", "BodySerialNumber", "CameraOwnerName"}:
            tags[name] = "[WITHHELD: sensitive metadata]"
        elif isinstance(value, (str, int, float, bool)):
            tags[name] = str(value)[:300]
    return {
        "format": image.format,
        "width": image.width,
        "height": image.height,
        "mode": image.mode,
        "file_size_bytes": len(data),
        "exif": tags,
        "privacy_note": "Image bytes are processed in memory and are not saved by this service. Sensitive GPS and device identifiers are withheld."
    }
