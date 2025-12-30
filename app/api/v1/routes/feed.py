from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.feed_service import refresh_to_latest_xml

router = APIRouter(prefix="/feed", tags=["Feed"])

@router.get("/feed.xml")
async def get_feed_xml():
    """
    One call: download the GZIP, decompress and return the XML.
    """
    try:
        xml_path = await refresh_to_latest_xml()
        return FileResponse(
            path=xml_path,
            media_type="application/xml",
            filename="feed.xml",
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
