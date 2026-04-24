from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import User, UserRole
from app.repositories.dataset_repository import get_dataset, list_datasets
from app.schemas.dataset import DatasetActionResponse, DatasetPreviewResponse, DatasetRead, DatasetValidationResponse
from app.services.auth_service import require_roles
from app.services.dataset_service import DatasetService


router = APIRouter(prefix="/datasets", tags=["datasets"])
dataset_service = DatasetService()


@router.post("/upload", response_model=DatasetRead)
def upload_dataset(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
) -> DatasetRead:
    return dataset_service.upload_dataset(db, title, file, current_user)


@router.get("", response_model=list[DatasetRead])
def get_datasets(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> list[DatasetRead]:
    return list_datasets(db)


@router.get("/{dataset_id}", response_model=DatasetRead)
def get_dataset_by_id(
    dataset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> DatasetRead:
    dataset = get_dataset(db, dataset_id)
    if not dataset:
        dataset_service._get_dataset_or_404(db, dataset_id)
    return dataset


@router.get("/{dataset_id}/preview", response_model=DatasetPreviewResponse)
def get_preview(
    dataset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> DatasetPreviewResponse:
    dataset = DatasetService()._get_dataset_or_404(db, dataset_id)
    table = dataset.tables[0]
    return DatasetPreviewResponse(dataset_id=dataset.id, preview=table.preview_json, schema=table.schema_json, row_count=dataset.row_count)


@router.post("/{dataset_id}/verify", response_model=DatasetActionResponse)
def verify_dataset(
    dataset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> DatasetActionResponse:
    dataset = dataset_service.verify_dataset(db, dataset_id, current_user)
    return DatasetActionResponse(dataset_id=dataset.id, status=dataset.status, message="Dataset verified")


@router.post("/{dataset_id}/reject", response_model=DatasetActionResponse)
def reject_dataset(
    dataset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> DatasetActionResponse:
    dataset = dataset_service.reject_dataset(db, dataset_id, current_user)
    return DatasetActionResponse(dataset_id=dataset.id, status=dataset.status, message="Dataset rejected")


@router.get("/{dataset_id}/validation", response_model=DatasetValidationResponse)
def get_validation(
    dataset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> DatasetValidationResponse:
    dataset = dataset_service._get_dataset_or_404(db, dataset_id)
    return DatasetValidationResponse(dataset_id=dataset.id, validation_summary=dataset.validation_summary)
