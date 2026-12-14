
import uuid
from pathlib import Path

from flask import Blueprint, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from crypto.encrypt import encrypt_file
from database.db import db, FileOperation


encryption_bp = Blueprint("encryption", __name__)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
ENCRYPTED_FOLDER = BASE_DIR / "encrypted_files"

ALLOWED_EXTENSIONS = {
    "txt", "pdf", "docx", "jpg", "jpeg",
    "png", "xlsx", "csv"
}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

def validate_password(password):
    if len(password) < 12:
        return "Password must contain at least 12 characters."

    if not any(char.isupper() for char in password):
        return "Password must contain at least one uppercase letter."

    if not any(char.islower() for char in password):
        return "Password must contain at least one lowercase letter."

    if not any(char.isdigit() for char in password):
        return "Password must contain at least one number."

    if not any(not char.isalnum() for char in password):
        return "Password must contain at least one special character."

    return None


@encryption_bp.route("/encrypt", methods=["POST"])
def encrypt():

    uploaded_file = request.files.get("file")
    password = request.form.get("password", "")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({
            "error": "Please select a file."
        }), 400

    if not password:
        return jsonify({
            "error": "Password is required."
        }), 400

    password_error = validate_password(password)

    if password_error:
        return jsonify({
            "error": password_error
        }), 400

    filename = secure_filename(uploaded_file.filename)

    if not filename:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    if not allowed_file(filename):
        return jsonify({
            "error": "File type not allowed."
        }), 400

    unique_id = uuid.uuid4().hex
    unique_filename = f"{unique_id}_{filename}"

    input_path = UPLOAD_FOLDER / unique_filename
    output_path = ENCRYPTED_FOLDER / f"{unique_filename}.enc"

    try:
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        ENCRYPTED_FOLDER.mkdir(parents=True, exist_ok=True)

        uploaded_file.save(input_path)

        if input_path.stat().st_size == 0:
            return jsonify({
                "error": "Empty files are not allowed."
            }), 400

        encrypted_path = encrypt_file(
            input_path,
            output_path,
            password
        )

        record = FileOperation(
            original_filename=filename,
            stored_filename=encrypted_path.name,
            operation="ENCRYPT",
            status="SUCCESS"
        )

        db.session.add(record)
        db.session.commit()

        return jsonify({
            "message": "File encrypted successfully!",
            "encrypted_file": encrypted_path.name,
            "download_url": f"/download/encrypted/{encrypted_path.name}"
        }), 200

    except Exception:
        db.session.rollback()

        try:
            failed_record = FileOperation(
                original_filename=filename,
                stored_filename=output_path.name,
                operation="ENCRYPT",
                status="FAILED"
            )

            db.session.add(failed_record)
            db.session.commit()

        except Exception:
            db.session.rollback()

        return jsonify({
            "error": "Encryption failed. Check the file and try again."
        }), 500
    finally:
        # Always remove temporary plaintext upload.
        if input_path.exists():
            input_path.unlink()

        # Remove incomplete encrypted output if encryption failed.
        if output_path.exists():
            record = FileOperation.query.filter_by(
                stored_filename=output_path.name,
                operation="ENCRYPT",
                status="SUCCESS"
            ).first()

            if record is None:
                output_path.unlink()
@encryption_bp.route("/download/encrypted/<path:filename>", methods=["GET"])
def download_encrypted(filename):

    # Reject directory traversal and invalid filenames.
    if not filename or Path(filename).name != filename:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    # Verify successful encryption in the database.
    record = FileOperation.query.filter_by(
        stored_filename=filename,
        operation="ENCRYPT",
        status="SUCCESS"
    ).first()

    if record is None:
        return jsonify({
            "error": "File not found or download not authorized."
        }), 404

    file_path = ENCRYPTED_FOLDER / filename

    if not file_path.is_file():
        return jsonify({
            "error": "File is no longer available."
        }), 404

    return send_from_directory(
        ENCRYPTED_FOLDER,
        filename,
        as_attachment=True
    )
