import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_workspace
from app.models import Workspace
from app.schemas.upload import UploadSummary
from app.services import upload_service
from app.services.csv_parser import CsvFormatError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/uploads", tags=["Uploads"])

MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("/csv", response_model=UploadSummary)
def upload_csv(
    file: UploadFile = File(...),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db),
):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Please upload a .csv file.")

    content = file.file.read(MAX_FILE_BYTES + 1)
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "File is larger than 5 MB.")

    try:
        return upload_service.import_campaign_csv(db, workspace.id, file.filename, content)
    except CsvFormatError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(error))
    except SQLAlchemyError:
        logger.exception("CSV import failed while saving")
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "The data could not be saved. Please try again.",
        )
