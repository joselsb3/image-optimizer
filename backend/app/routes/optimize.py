from flask import Blueprint, request, jsonify, send_file
from ..utils.validation import validate_file
from ..services.processing import compress_image, convert_format, resize_image, auto_optimize
from io import BytesIO

optimize_bp = Blueprint("optimize", __name__, url_prefix="/api")


@optimize_bp.route("/optimize", methods=["POST"])
def optimize():
    # 1. Validate file presence
    if "file" not in request.files:
        return jsonify({"error": "No file provided", "code": "MISSING_FILE"}), 400

    file = request.files["file"]

    # 2. Validate MIME type and size
    error = validate_file(file)
    if error:
        return jsonify(error), error.get("status", 400)

    # 3. Read params
    quality     = int(request.form.get("quality", 85))
    auto        = request.form.get("autoOptimize", "false").lower() == "true"
    target_fmt  = request.form.get("targetFormat", None)
    max_width   = request.form.get("maxWidth", None)
    max_height  = request.form.get("maxHeight", None)

    image_bytes  = file.read()
    original_size = len(image_bytes)

    # 4. Process image
    try:
        if auto:
            optimized_bytes, params = auto_optimize(image_bytes)
            target_fmt = params.get("format", "jpeg")
        else:
            img, target_fmt = convert_format(image_bytes, target_fmt)

            if max_width or max_height:
                img = resize_image(
                    img,
                    int(max_width)  if max_width  else None,
                    int(max_height) if max_height else None,
                )

            optimized_bytes = compress_image(img, quality, target_fmt)

    except Exception as e:
        return jsonify({"error": str(e), "code": "PROCESSING_ERROR"}), 500

    # 5. Build and return response
    optimized_size = len(optimized_bytes)
    mime = "image/jpeg" if target_fmt in ("jpeg", "jpg") else "image/png"
    ext  = "jpg"        if target_fmt in ("jpeg", "jpg") else "png"

    response = send_file(
        BytesIO(optimized_bytes),
        mimetype=mime,
        download_name=f"optimized.{ext}",
        as_attachment=False,
    )
    response.headers["X-Original-Size"]  = str(original_size)
    response.headers["X-Optimized-Size"] = str(optimized_size)
    response.headers["X-Saved-Bytes"]    = str(original_size - optimized_size)

    return response

