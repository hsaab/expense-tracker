"""Connected account listing."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Account, PlaidItem
from app.schemas import AccountOut

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("", response_model=list[AccountOut])
def list_accounts(db: Session = Depends(get_db)) -> list[AccountOut]:
    """List all connected accounts (e.g. each Chase card)."""
    rows = db.query(Account, PlaidItem).join(PlaidItem, Account.plaid_item_id == PlaidItem.id).all()
    out: list[AccountOut] = []
    for acc, item in rows:
        out.append(
            AccountOut(
                id=acc.id,
                plaid_account_id=acc.plaid_account_id,
                name=acc.name,
                mask=acc.mask,
                subtype=acc.subtype,
                nickname=acc.nickname,
                institution_name=item.institution_name,
                plaid_item_id=item.id,
            )
        )
    return out
