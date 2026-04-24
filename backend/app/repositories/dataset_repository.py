from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.entities import DataSource, DataSourceType, Dataset, DatasetTable


def get_or_create_file_source(db: Session) -> DataSource:
    source = db.scalar(select(DataSource).where(DataSource.source_type == DataSourceType.file))
    if source:
        return source
    source = DataSource(
        name="Manual file import",
        source_type=DataSourceType.file,
        description="CSV/XLSX/JSON uploads for MVP ingestion",
    )
    db.add(source)
    db.flush()
    return source


def list_datasets(db: Session) -> list[Dataset]:
    stmt = select(Dataset).options(selectinload(Dataset.tables)).order_by(Dataset.created_at.desc())
    return list(db.scalars(stmt).all())


def get_dataset(db: Session, dataset_id: int) -> Dataset | None:
    stmt = select(Dataset).options(selectinload(Dataset.tables)).where(Dataset.id == dataset_id)
    return db.scalar(stmt)


def create_dataset_table(db: Session, dataset_id: int, name: str, schema_json: dict, preview_json: list[dict], raw_data_path: str) -> DatasetTable:
    table = DatasetTable(
        dataset_id=dataset_id,
        name=name,
        schema_json=schema_json,
        preview_json=preview_json,
        raw_data_path=raw_data_path,
    )
    db.add(table)
    db.flush()
    return table
