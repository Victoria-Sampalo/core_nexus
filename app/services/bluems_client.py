import httpx
from app.core.config import settings

async def get_campaigns(account_id: str):
    url = f"{settings.bluems_base_url}/v1/accounts/{account_id}/campaigns"
    params = {"apiKey": settings.api_key_bluems}

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            url,
            params=params,
            headers={"Accept": "application/json"}
        )
        response.raise_for_status()
        return response.json()
