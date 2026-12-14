
from pathlib import Path
import os

from flask import Flask, render_template, jsonify
from flask_wtf.csrf import CSRFProtect

from database.db import db, FileOperation
from routes.encryption import encryption_bp
from routes.decryption import decryption_bp


BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)

# Application security configuration
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError(
        "FLASK_SECRET_KEY environment variable is missing."
    )

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

# CSRF protection configuration
app.config["WTF_CSRF_ENABLED"] = True
app.config["WTF_CSRF_TIME_LIMIT"] = 3600

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{BASE_DIR / 'database' / 'file_encryption.db'}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize extensions
db.init_app(app)
csrf = CSRFProtect(app)

# Register application routes
app.register_blueprint(encryption_bp)
app.register_blueprint(decryption_bp)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/history", methods=["GET"])
def activity_history():
    try:
        total_operations = FileOperation.query.count()

        total_encrypted = FileOperation.query.filter_by(
            operation="ENCRYPT",
            status="SUCCESS"
        ).count()

        total_decrypted = FileOperation.query.filter_by(
            operation="DECRYPT",
            status="SUCCESS"
        ).count()

        total_failed = FileOperation.query.filter_by(
            status="FAILED"
        ).count()

        records = (
            FileOperation.query
            .order_by(
                FileOperation.timestamp.desc(),
                FileOperation.id.desc()
            )
            .limit(100)
            .all()
        )

        history = []

        for record in records:
            history.append({
                "id": record.id,
                "filename": record.original_filename,
                "operation": record.operation,
                "status": record.status,
                "timestamp": (
                    record.timestamp.isoformat()
                    if record.timestamp else None
                )
            })

        return jsonify({
            "statistics": {
                "total_operations": total_operations,
                "total_encrypted": total_encrypted,
                "total_decrypted": total_decrypted,
                "total_failed": total_failed
            },
            "history": history
        }), 200

    except Exception:
        app.logger.exception("Failed to retrieve activity history")

        return jsonify({
            "error": "Unable to retrieve activity history."
        }), 500


def initialize_database():
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")


if __name__ == "__main__":
    initialize_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
