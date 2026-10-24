from typing import Optional

from pydantic import BaseModel, ConfigDict
from sqlmodel import Field, SQLModel


class Prediction(SQLModel, table=True):
    __tablename__ = "predictions"

    id: Optional[int] = Field(default=None, primary_key=True)
    owner_id: int = Field(foreign_key="users.id")
    text: str
    intent: str
    created_at: str


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str


class PredictionResponse(BaseModel):
    id: int
    text: str
    intent: str
    created_at: str
