"""Image cleaning and preprocessing helpers.

Beginner note: every model needs predictable input. Here we convert the
image to RGB, limit its size for fast inference, and remember the scale so
bounding boxes can be converted back to the original image size.
"""

from io import BytesIO

from PIL import Image, UnidentifiedImageError


class InvalidImageError(ValueError):
    pass


def load_image(image_bytes: bytes) -> Image.Image:
    if not image_bytes:
        raise InvalidImageError("Empty image file")
    try:
        image = Image.open(BytesIO(image_bytes))
        image.verify()
        # verify() consumes the file, so open it again for actual use.
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError("Uploaded file is not a valid image") from exc
    return image


def resize_for_inference(image: Image.Image, max_size: int = 640):
    """Return (resized_image, scale_x, scale_y)."""
    width, height = image.size
    if max(width, height) <= max_size:
        return image.copy(), 1.0, 1.0

    scale = max_size / max(width, height)
    new_size = (max(1, int(width * scale)), max(1, int(height * scale)))
    resized = image.resize(new_size, Image.Resampling.LANCZOS)
    return resized, width / new_size[0], height / new_size[1]
