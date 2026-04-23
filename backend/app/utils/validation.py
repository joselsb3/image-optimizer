ALLOWED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png"}
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def _get_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_file(file) -> dict | None:
    """
    Validate an incoming FileStorage object.
    Returns an error dict (with a 'status' key) or None if valid.
    """
    # Check filename and extension
    if not file.filename:
        return {"error": "No filename provided", "code": "MISSING_FILE", "status": 400}

    ext = _get_extension(file.filename)
    if ext not in ALLOWED_EXTENSIONS:
        return {
            "error": f"File extension '.{ext}' is not allowed. Allowed: jpg, jpeg, png.",
            "code": "INVALID_FILE_TYPE",
            "status": 415,
        }

    # Check MIME type from Content-Type header
    mime = file.mimetype or ""
    if mime not in ALLOWED_MIME_TYPES:
        return {
            "error": f"MIME type '{mime}' is not allowed.",
            "code": "INVALID_FILE_TYPE",
            "status": 415,
        }

    # Check file size by reading stream length
    file.stream.seek(0, 2)       # seek to end
    size = file.stream.tell()
    file.stream.seek(0)          # reset to start

    if size > MAX_FILE_SIZE:
        return {
            "error": f"File size {size} bytes exceeds maximum allowed 10 MB.",
            "code": "FILE_TOO_LARGE",
            "status": 413,
        }

    return None

