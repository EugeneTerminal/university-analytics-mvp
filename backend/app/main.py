from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.models.entities import DataSource, DataSourceType, User, UserRole
from app.routers import ai, analytics, auth, datasets, powerbi, reports
from app.services.auth_service import hash_password


settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    seed_initial_data()


def seed_initial_data() -> None:
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@example.com").first():
            db.add_all(
                [
                    User(email="admin@example.com", password_hash=hash_password("admin123"), role=UserRole.admin),
                    User(email="analyst@example.com", password_hash=hash_password("analyst123"), role=UserRole.analyst),
                    User(email="manager@example.com", password_hash=hash_password("manager123"), role=UserRole.manager),
                ]
            )
        if not db.query(DataSource).filter(DataSource.source_type == DataSourceType.file).first():
            db.add(
                DataSource(
                    name="Manual file import",
                    source_type=DataSourceType.file,
                    description="MVP upload source for Excel, CSV and JSON files",
                )
            )
        db.commit()
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(datasets.router)
app.include_router(analytics.router)
app.include_router(ai.router)
app.include_router(reports.router)
app.include_router(powerbi.router)
