from app import app
from database.db import db, FileOperation


def test_database_record_creation():
    with app.app_context():

        record = FileOperation(
            original_filename="pytest_test.txt",
            stored_filename="pytest_test.txt.enc",
            operation="ENCRYPT",
            status="SUCCESS"
        )

        db.session.add(record)
        db.session.commit()

        try:
            saved_record = db.session.get(
                FileOperation,
                record.id
            )

            assert saved_record is not None
            assert saved_record.original_filename == "pytest_test.txt"
            assert saved_record.operation == "ENCRYPT"
            assert saved_record.status == "SUCCESS"

        finally:
            db.session.delete(record)
            db.session.commit()