
import uuid
from pathlib import Path

from flask import Blueprint, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from crypto.decrypt import decrypt_file
from database.db import db, FileOperation


decryption_bp = Blueprint("decryption", __name__)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
DECRYPTED_FOLDER = BASE_DIR / "decrypted_files"


@decryption_bp.route("/decrypt", methods=["POST"])
def decrypt():

    uploaded_file = request.files.get("file")
    password = request.form.get("password", "")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({
            "error": "Please select an encrypted file."
        }), 400

    if not password:
        return jsonify({
            "error": "Password is required."
        }), 400

    filename = secure_filename(uploaded_file.filename)

    if not filename or not filename.lower().endswith(".enc"):
        return jsonify({
            "error": "Please upload a valid .enc file."
        }), 400

    unique_id = uuid.uuid4().hex

    input_filename = f"{unique_id}_{filename}"
    input_path = UPLOAD_FOLDER / input_filename

    output_filename = f"{unique_id}_{filename[:-4]}"
    output_path = DECRYPTED_FOLDER / output_filename

    operation_succeeded = False

    try:
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        DECRYPTED_FOLDER.mkdir(parents=True, exist_ok=True)

        uploaded_file.save(input_path)

        if input_path.stat().st_size == 0:
            return jsonify({
                "error": "Empty encrypted files are not allowed."
            }), 400

        decrypted_path = decrypt_file(
            input_path,
            output_path,
            password
        )

        record = FileOperation(
            original_filename=filename[:-4],
            stored_filename=decrypted_path.name,
            operation="DECRYPT",
            status="SUCCESS"
        )

        db.session.add(record)
        db.session.commit()

        operation_succeeded = True

        return jsonify({
            "message": "File decrypted successfully!",
            "decrypted_file": decrypted_path.name,
            "download_url": f"/download/decrypted/{decrypted_path.name}"
        }), 200

    except Exception:
        db.session.rollback()

        try:
            failed_record = FileOperation(
                original_filename=filename[:-4],
                stored_filename=output_path.name,
                operation="DECRYPT",
                status="FAILED"
            )

            db.session.add(failed_record)
            db.session.commit()

        except Exception:
            db.session.rollback()

        return jsonify({
            "error": "Decryption failed. Check the password and encrypted file."
        }), 400

    finally:
        # Always remove the temporary encrypted upload.
        if input_path.exists():
            input_path.unlink()

        # Remove incomplete decrypted output if decryption failed.
        if not operation_succeeded and output_path.exists():
            output_path.unlink()


@decryption_bp.route("/download/decrypted/<path:filename>", methods=["GET"])
def download_decrypted(filename):

    # Reject directory traversal and invalid filenames.
    if not filename or Path(filename).name != filename:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    # Verify successful decryption in the database.
    record = FileOperation.query.filter_by(
        stored_filename=filename,
        operation="DECRYPT",
        status="SUCCESS"
    ).first()

    if record is None:
        return jsonify({
            "error": "File not found or download not authorized."
        }), 404

    file_path = DECRYPTED_FOLDER / filename

    if not file_path.is_file():
        return jsonify({
            "error": "File is no longer available."
        }), 404

    return send_from_directory(
        DECRYPTED_FOLDER,
        filename,
        as_attachment=True
    )
