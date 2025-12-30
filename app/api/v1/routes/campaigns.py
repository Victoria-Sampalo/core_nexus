from fastapi import APIRouter, HTTPException
from app.services.bluems_client import get_campaigns

router = APIRouter(
    prefix="/campaigns",
    tags=["Campaigns"]
)

@router.get("/{account_id}")
async def fetch_campaigns(account_id: str):
    try:
        return await get_campaigns(account_id)
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Error communicating with external service"
        )
