from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import settings


class LocalStorageService:
    def __init__(self) -> None:
        self.base_path = Path(settings.storage_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, file: UploadFile, organization_id: str) -> str:
        org_path = self.base_path / organization_id
        org_path.mkdir(parents=True, exist_ok=True)
        destination = org_path / f"{uuid4()}-{file.filename}"
        contents = await file.read()
        destination.write_bytes(contents)
        return str(destination)
