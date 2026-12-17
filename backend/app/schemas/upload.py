from pydantic import BaseModel


class RowErrorOut(BaseModel):
    row: int
    message: str


class UploadSummary(BaseModel):
    filename: str
    rows_in_file: int
    rows_imported: int
    rows_skipped_invalid: int
    rows_skipped_existing: int
    campaigns_created: int
    errors: list[RowErrorOut]
    errors_truncated: bool
