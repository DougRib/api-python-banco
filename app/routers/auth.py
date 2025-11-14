from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from .. import schemas
from ..auth import authenticate_user, create_access_token, get_password_hash, get_user_by_email
from ..database import get_session
from ..models import Account, User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.RegistrationResponse, status_code=status.HTTP_201_CREATED)
async def register_user(payload: schemas.UserCreate, session: AsyncSession = Depends(get_session)):
    existing = await get_user_by_email(session, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(email=payload.email, full_name=payload.full_name, hashed_password=get_password_hash(payload.password))
    account = Account(owner=user)

    session.add_all([user, account])
    await session.commit()
    await session.refresh(user)
    await session.refresh(account)

    return schemas.RegistrationResponse(user=user, account=account)


@router.post("/login", response_model=schemas.Token)
async def login(payload: schemas.UserLogin, session: AsyncSession = Depends(get_session)):
    user = await authenticate_user(session, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token({"sub": str(user.id), "email": user.email})
    return schemas.Token(access_token=access_token)
