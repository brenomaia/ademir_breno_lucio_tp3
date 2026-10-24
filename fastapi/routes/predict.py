from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models.prediction import Prediction, PredictionResponse, PredictRequest
from models.user import User
from security.auth_helpers import get_current_user

predict_router = APIRouter()

# o modelo de ML entra no TP3, por enquanto a intencao e fixa
MOCK_INTENT = "Technical issue"


@predict_router.post("/predict", response_model=PredictionResponse, status_code=status.HTTP_201_CREATED)
async def predict(
    body: PredictRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    prediction = Prediction(
        owner_id=current_user.id,
        text=body.text,
        intent=MOCK_INTENT,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    session.add(prediction)
    session.commit()
    session.refresh(prediction)
    return prediction


@predict_router.get("/predictions", response_model=list[PredictionResponse])
async def list_predictions(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    return session.exec(select(Prediction).where(Prediction.owner_id == current_user.id)).all()


@predict_router.get("/predictions/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    prediction = session.get(Prediction, prediction_id)

    # BOLA: so retorna se a prediction for do usuario
    if prediction is None or prediction.owner_id != current_user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Prediction not found")

    return prediction
