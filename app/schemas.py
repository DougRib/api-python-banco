from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field

from .models import TransactionType


class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None


class UserCreate(UserBase):
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRead(UserBase):
    id: int

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: int | None = None
    email: EmailStr | None = None


class AccountRead(BaseModel):
    id: int
    account_number: str
    balance: Decimal

    model_config = {"from_attributes": True}


class TransactionBase(BaseModel):
    amount: Decimal = Field(gt=0)
    description: str | None = Field(default=None, max_length=255)


class TransactionRead(TransactionBase):
    id: int
    transaction_type: TransactionType
    created_at: datetime

    model_config = {"from_attributes": True}


class StatementResponse(BaseModel):
    account: AccountRead
    transactions: list[TransactionRead]


class DepositRequest(TransactionBase):
    pass


class WithdrawRequest(TransactionBase):
    pass


class RegistrationResponse(BaseModel):
    user: UserRead
    account: AccountRead
