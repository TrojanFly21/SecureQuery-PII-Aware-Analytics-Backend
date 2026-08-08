from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.dependencies import get_current_user
from db.session import get_db
from models.dataset import Dataset
from schemas.qa import QuestionRequest, QuestionResponse
from services.analytics_service import (
    AnalyticsError,
    AnalyticsService,
    PIIViolation,
    UnsupportedAnalyticsQuestion,
)


router = APIRouter(prefix="/qa", tags=["Question Answering"])
analytics_service = AnalyticsService()


@router.post("/ask", response_model=QuestionResponse)
def ask_question(
    payload: QuestionRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dataset = (
        db.query(Dataset)
        .filter(
            Dataset.id == payload.dataset_id,
            Dataset.owner_id == current_user.id,
        )
        .first()
    )

    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    try:
        df = analytics_service.load_dataset(dataset.sanitized_file_path)
        return analytics_service.answer_question(
            df=df,
            question=payload.question,
            pii_columns=dataset.pii_columns or {},
        )
    except PIIViolation as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except UnsupportedAnalyticsQuestion as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AnalyticsError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except (FileNotFoundError, OSError) as exc:
        raise HTTPException(status_code=500, detail="Sanitized dataset is unavailable") from exc
