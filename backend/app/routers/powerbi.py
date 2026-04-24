from typing import Annotated

from fastapi import APIRouter, Depends

from app.models.entities import User, UserRole
from app.services.auth_service import require_roles


router = APIRouter(prefix="/powerbi", tags=["powerbi"])


@router.get("/config")
def get_powerbi_config(
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> dict:
    return {
        "enabled": False,
        "reportId": "mock-report-id",
        "embedUrl": "https://app.powerbi.com/reportEmbed?reportId=mock-report-id",
        "accessToken": "mock-access-token",
        "comment": "Power BI Embedded will be connected on the next implementation stage.",
    }
