
import uuid
from pathlib import Path

from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from crypto.encrypt import encrypt_file
from database.db import db, FileOperation


encryption_bp = Blueprint("encryption", __name__)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
ENCRYPTED_FOLDER = BASE_DIR / "encrypted_files"


@encryption_bp.route("/encrypt", methods=["POST"])
def encrypt():

    uploaded_file = request.files.get("file")
    password = request.form.get("password", "")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({"error": "Please select a file."}), 400

    if not password:
        return jsonify({"error": "Password is required."}), 400

    filename = secure_filename(uploaded_file.filename)

    if not filename:
        return jsonify({"error": "Invalid filename."}), 400

    # Generate a unique filename to prevent collisions
    unique_id = uuid.uuid4().hex
    unique_filename = f"{unique_id}_{filename}"

    input_path = UPLOAD_FOLDER / unique_filename
    output_path = ENCRYPTED_FOLDER / f"{unique_filename}.enc"

    try:
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        ENCRYPTED_FOLDER.mkdir(parents=True, exist_ok=True)

        uploaded_file.save(input_path)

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
            "encrypted_file": encrypted_path.name
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Encryption failed. Check the file and try again."
        }), 500

    finally:
        # Remove temporary plaintext upload
        if input_path.exists():
            input_path.unlink()
