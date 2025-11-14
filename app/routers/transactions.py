from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from .. import schemas
from ..auth import get_current_user
from ..database import get_session
from ..models import Account, Transaction, TransactionType, User

router = APIRouter(prefix="/transactions", tags=["transactions"])


async def _get_account_for_user(session: AsyncSession, user: User) -> Account:
    result = await session.execute(select(Account).where(Account.user_id == user.id))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found for user")
    return account


async def _persist_transaction(
    session: AsyncSession,
    account: Account,
    amount: Decimal,
    tx_type: TransactionType,
    description: str | None,
) -> Transaction:
    transaction = Transaction(
        account_id=account.id,
        amount=amount,
        transaction_type=tx_type,
        description=description,
    )

    if tx_type == TransactionType.DEPOSIT:
        account.balance = account.balance + amount
    else:
        if account.balance < amount:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient funds")
        account.balance = account.balance - amount

    session.add_all([transaction, account])
    await session.commit()
    await session.refresh(transaction)
    return transaction


@router.post("/deposit", response_model=schemas.TransactionRead, status_code=status.HTTP_201_CREATED)
async def deposit(
    payload: schemas.DepositRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    account = await _get_account_for_user(session, current_user)
    transaction = await _persist_transaction(
        session=session,
        account=account,
        amount=payload.amount,
        tx_type=TransactionType.DEPOSIT,
        description=payload.description,
    )
    return transaction


@router.post("/withdraw", response_model=schemas.TransactionRead)
async def withdraw(
    payload: schemas.WithdrawRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    account = await _get_account_for_user(session, current_user)
    transaction = await _persist_transaction(
        session=session,
        account=account,
        amount=payload.amount,
        tx_type=TransactionType.WITHDRAW,
        description=payload.description,
    )
    return transaction


@router.get("/statement", response_model=schemas.StatementResponse)
async def statement(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    limit: int = Query(50, gt=0, le=200),
    offset: int = Query(0, ge=0),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
):
    account = await _get_account_for_user(session, current_user)

    stmt: Select[Transaction] = select(Transaction).where(Transaction.account_id == account.id)

    if start_date:
        stmt = stmt.where(Transaction.created_at >= start_date)
    if end_date:
        stmt = stmt.where(Transaction.created_at <= end_date)

    stmt = stmt.order_by(Transaction.created_at.desc()).offset(offset).limit(limit)

    result = await session.execute(stmt)
    transactions = result.scalars().all()

    return schemas.StatementResponse(account=account, transactions=transactions)
