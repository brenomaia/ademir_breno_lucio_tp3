from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from database import get_session
from security.auth_helpers import generate_token
from security.rate_limit import limiter

auth_router = APIRouter()


@auth_router.post("/auth/token")
@limiter.limit("10/minute")
async def authenticate(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[Session, Depends(get_session)],
):
    token = generate_token(form_data.username, form_data.password, session)
    return {"access_token": token, "token_type": "bearer"}
