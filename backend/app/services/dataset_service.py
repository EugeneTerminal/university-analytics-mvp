from __future__ import annotations

from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.importers.file_importer import FileImporter
from app.models.entities import Dataset, DatasetStatus, User
from app.repositories.dataset_repository import create_dataset_table, get_dataset, get_or_create_file_source
from app.services.audit_service import log_action


class DatasetService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.importer = FileImporter()

    def upload_dataset(self, db: Session, title: str | None, file: UploadFile, user: User) -> Dataset:
        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in self.importer.supported_extensions:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only CSV, XLSX and JSON are supported.")

        stored_name = f"{uuid4().hex}{suffix}"
        file_path = self.settings.uploads_dir / stored_name
        self._save_upload(file.file, file_path)

        try:
            imported = self.importer.import_file(file_path)
        except Exception as exc:
            if file_path.exists():
                file_path.unlink()
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        source = get_or_create_file_source(db)
        dataset = Dataset(
            title=title or Path(file.filename or "uploaded_dataset").stem,
            source_id=source.id,
            uploaded_by=user.id,
            status=DatasetStatus.uploaded,
            period_start=imported.period_start,
            period_end=imported.period_end,
            original_filename=file.filename or stored_name,
            row_count=imported.row_count,
            validation_summary=imported.validation_summary,
        )
        db.add(dataset)
        db.flush()

        create_dataset_table(
            db,
            dataset_id=dataset.id,
            name="main",
            schema_json=imported.schema,
            preview_json=imported.preview,
            raw_data_path=str(file_path),
        )
        log_action(db, user, "dataset.upload", "Dataset", dataset.id, {"filename": dataset.original_filename})
        db.commit()
        db.refresh(dataset)
        return get_dataset(db, dataset.id) or dataset

    def verify_dataset(self, db: Session, dataset_id: int, user: User) -> Dataset:
        dataset = self._get_dataset_or_404(db, dataset_id)
        dataset.status = DatasetStatus.verified
        log_action(db, user, "dataset.verify", "Dataset", dataset.id, {"status": dataset.status.value})
        db.commit()
        db.refresh(dataset)
        return dataset

    def reject_dataset(self, db: Session, dataset_id: int, user: User) -> Dataset:
        dataset = self._get_dataset_or_404(db, dataset_id)
        dataset.status = DatasetStatus.rejected
        log_action(db, user, "dataset.reject", "Dataset", dataset.id, {"status": dataset.status.value})
        db.commit()
        db.refresh(dataset)
        return dataset

    def _get_dataset_or_404(self, db: Session, dataset_id: int) -> Dataset:
        dataset = get_dataset(db, dataset_id)
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
        return dataset

    def _save_upload(self, upload_stream: BinaryIO, path: Path) -> None:
        with path.open("wb") as output:
            output.write(upload_stream.read())
