from io import BytesIO
from PIL import Image
from app.services.processing import compress_image, convert_format, resize_image


def _make_jpeg_bytes(width=100, height=100) -> bytes:
    img = Image.new("RGB", (width, height), color=(255, 0, 0))
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


def test_compress_image_reduces_size():
    original = _make_jpeg_bytes(800, 600)
    pil, fmt = convert_format(original, "jpeg")
    compressed = compress_image(pil, 50, fmt)
    assert len(compressed) < len(original)


def test_resize_image_maintains_aspect_ratio():
    original = _make_jpeg_bytes(800, 400)
    pil, _ = convert_format(original, "jpeg")
    resized = resize_image(pil, max_width=400, max_height=None)
    assert resized.size[0] == 400
    assert resized.size[1] == 200


def test_convert_png_to_jpeg_removes_alpha():
    img = Image.new("RGBA", (100, 100), (0, 128, 255, 128))
    buf = BytesIO()
    img.save(buf, format="PNG")
    png_bytes = buf.getvalue()

    pil, fmt = convert_format(png_bytes, "jpeg")
    assert fmt in ("jpeg", "jpg")
    assert pil.mode == "RGB"

