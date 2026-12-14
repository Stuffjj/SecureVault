from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class FileOperation(db.Model):
    __tablename__ = "file_operations"

    id = db.Column(db.Integer, primary_key=True)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    operation = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    timestamp = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp(),
        nullable=False
    )

    def __repr__(self):
        return f"<FileOperation {self.id}: {self.operation}>"