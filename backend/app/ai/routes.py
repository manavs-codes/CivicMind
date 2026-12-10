
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.ai.predict import predict_category
from app.routes.auth import get_current_user


router = APIRouter(
    prefix="/ai",
    tags=["AI Complaint Prediction"]
)
CONFIDENCE_THRESHOLD = 0.50

class ComplaintPredictionRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=2000)

    model_config = ConfigDict(extra="forbid")


@router.post("/predict-category")
def predict_complaint_category(
    request: ComplaintPredictionRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        result = predict_category(request.text)

        result["requires_confirmation"] = (
            result["confidence"] < CONFIDENCE_THRESHOLD
        )

        return result

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="AI model is not available. Please train the model first."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while predicting the complaint category."
        )