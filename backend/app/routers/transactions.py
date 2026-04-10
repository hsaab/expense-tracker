"""Transaction queries."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Account, Transaction
from app.schemas import TransactionListResponse, TransactionOut

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=TransactionListResponse)
def list_transactions(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    account_id: int | None = None,
    q: str | None = None,
) -> TransactionListResponse:
    """Paginated transactions with optional search."""
    query = db.query(Transaction).join(Account, Transaction.account_id == Account.id)
    if account_id is not None:
        query = query.filter(Transaction.account_id == account_id)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Transaction.name.ilike(like), Transaction.merchant_name.ilike(like))
        )
    total = query.count()
    rows = (
        query.order_by(Transaction.date.desc(), Transaction.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    masks = {a.id: a.mask for a in db.query(Account).all()}
    items = [
        TransactionOut(
            id=t.id,
            plaid_transaction_id=t.plaid_transaction_id,
            account_id=t.account_id,
            amount=t.amount,
            date=t.date,
            name=t.name,
            merchant_name=t.merchant_name,
            category_primary=t.category_primary,
            pending=t.pending,
            account_mask=masks.get(t.account_id),
        )
        for t in rows
    ]
    return TransactionListResponse(items=items, total=total, page=page, page_size=page_size)
