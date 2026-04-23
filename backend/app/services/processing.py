from io import BytesIO
import cv2
import numpy as np
from PIL import Image


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _bytes_to_cv2(image_bytes: bytes):
    """Convert raw bytes to a BGR OpenCV image array."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)


def _pil_to_bytes(pil_image: Image.Image, fmt: str, quality: int = 85) -> bytes:
    """Encode a PIL image to bytes."""
    output = BytesIO()
    fmt = "JPEG" if fmt in ("jpeg", "jpg") else "PNG"
    save_kwargs = {"quality": quality} if fmt == "JPEG" else {"optimize": True}
    pil_image.save(output, format=fmt, **save_kwargs)
    return output.getvalue()


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def convert_format(image_bytes: bytes, target_format: str | None):
    """
    Open image with Pillow; handle alpha channel when converting to JPEG.
    Returns (PIL.Image, resolved_format_str).
    """
    pil = Image.open(BytesIO(image_bytes))
    src_fmt = pil.format.lower() if pil.format else "jpeg"
    resolved = target_format.lower() if target_format else src_fmt

    if resolved in ("jpeg", "jpg") and pil.mode in ("RGBA", "LA", "P"):
        background = Image.new("RGB", pil.size, (255, 255, 255))
        alpha = pil.convert("RGBA").split()[3]
        background.paste(pil.convert("RGBA"), mask=alpha)
        pil = background
    elif pil.mode not in ("RGB", "RGBA", "L"):
        pil = pil.convert("RGB")

    return pil, resolved


def resize_image(pil_image: Image.Image, max_width: int | None, max_height: int | None) -> Image.Image:
    """
    Resize image maintaining aspect ratio.
    Only downscales; never upscales.
    """
    original_width, original_height = pil_image.size
    ratio = 1.0

    if max_width and original_width > max_width:
        ratio = min(ratio, max_width / original_width)
    if max_height and original_height > max_height:
        ratio = min(ratio, max_height / original_height)

    if ratio < 1.0:
        new_size = (int(original_width * ratio), int(original_height * ratio))
        return pil_image.resize(new_size, Image.LANCZOS)

    return pil_image


def compress_image(pil_image: Image.Image, quality: int, target_format: str) -> bytes:
    """
    Compress a PIL image to bytes using the given quality and format.
    quality: 0-100, only meaningful for JPEG output.
    """
    quality = max(0, min(100, quality))
    return _pil_to_bytes(pil_image, target_format, quality)


def auto_optimize(image_bytes: bytes, min_ssim: float = 0.92):
    """
    Heuristic auto-optimizer: tries a set of quality levels and picks the
    best balance between file size reduction and structural similarity (SSIM).

    Returns (optimized_bytes, params_dict).
    """
    from skimage.metrics import structural_similarity as ssim_metric

    candidates = [95, 85, 75, 65, 50]
    pil, fmt = convert_format(image_bytes, "jpeg")
    original_size = len(image_bytes)

    # Grayscale numpy arrays for SSIM comparison
    original_gray = np.array(pil.convert("L"))

    best_score   = -1
    best_bytes   = image_bytes
    best_params  = {"format": "jpeg", "quality": 85}

    for q in candidates:
        encoded = _pil_to_bytes(pil, "jpeg", q)
        size    = len(encoded)

        candidate_pil  = Image.open(BytesIO(encoded)).convert("L")
        candidate_gray = np.array(candidate_pil)

        similarity = ssim_metric(original_gray, candidate_gray)

        if similarity < min_ssim:
            continue  # below acceptable quality threshold

        normalized_size = 1 - (size / original_size)
        score = 0.6 * normalized_size + 0.4 * similarity

        if score > best_score:
            best_score  = score
            best_bytes  = encoded
            best_params = {"format": "jpeg", "quality": q, "ssim": round(similarity, 4)}

    return best_bytes, best_params

