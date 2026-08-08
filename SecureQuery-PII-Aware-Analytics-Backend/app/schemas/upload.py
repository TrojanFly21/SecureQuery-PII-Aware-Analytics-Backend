from typing import Any

from pydantic import BaseModel


class UploadResponse(BaseModel):
    dataset_id: int
    rows: int
    columns: int
    pii_columns: dict[str, Any]


class DatasetResponse(BaseModel):
    dataset_id: list[int]
