from pathlib import Path
import gzip
import time
import asyncio

import httpx
import aiofiles

from app.core.config import settings

_refresh_lock = asyncio.Lock()
_last_refresh_ts = 0.0  # para cooldown (opcional)

def _ensure_dirs() -> Path:
    base = Path(settings.storage_dir) / "feeds"
    base.mkdir(parents=True, exist_ok=True)
    return base


async def refresh_to_latest_xml() -> Path:
    """
    Download the GZIP file, extract it to XML, and create latest.xml.
Protected against concurrent duplicate calls.
    """
    global _last_refresh_ts

    base = _ensure_dirs()
    gz_tmp = base / "latest.xml.gz.tmp"
    xml_tmp = base / "latest.xml.tmp"
    xml_final = base / "latest.xml"

    # Evita que 2 refresh se ejecuten a la vez
    async with _refresh_lock:

        # (Opcional) cooldown: no refrescar más de una vez cada X segundos
        cooldown_s = getattr(settings, "refresh_cooldown_seconds", 0)
        now = time.time()
        if cooldown_s and (now - _last_refresh_ts) < cooldown_s and xml_final.exists():
            return xml_final

        # 1) Descargar GZIP a archivo temporal
        max_gz = settings.max_gzip_mb * 1024 * 1024
        downloaded = 0

        async with httpx.AsyncClient(timeout=180.0, follow_redirects=True) as client:
            async with client.stream("GET", settings.product_feed_url) as r:
                r.raise_for_status()
                async with aiofiles.open(gz_tmp, "wb") as f:
                    async for chunk in r.aiter_bytes(1024 * 1024):
                        downloaded += len(chunk)
                        if downloaded > max_gz:
                            raise ValueError("GZIP too large (limit exceeded).")
                        await f.write(chunk)

        # 2) Descomprimir a XML temporal con límite
        max_xml = settings.max_xml_mb * 1024 * 1024
        written = 0

        with gzip.open(gz_tmp, "rb") as f_in, open(xml_tmp, "wb") as f_out:
            while True:
                chunk = f_in.read(1024 * 1024)
                if not chunk:
                    break
                written += len(chunk)
                if written > max_xml:
                    raise ValueError("XML too large (limit exceeded).")
                f_out.write(chunk)

        # 3) Renombrado atómico: tmp -> final
        # Si existe, lo reemplazamos de forma segura
        xml_tmp.replace(xml_final)

        # 4) Limpieza
        try:
            gz_tmp.unlink(missing_ok=True)
        except Exception:
            pass

        _last_refresh_ts = time.time()
        return xml_final
