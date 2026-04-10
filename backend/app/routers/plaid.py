"""Plaid Link and sync endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import PlaidItem
from app.schemas import ExchangeTokenRequest, ExchangeTokenResponse, LinkTokenResponse, SyncRequest, SyncResponse
from app.services import plaid_service
from app.services.sync_service import refresh_recurring_streams, register_item_from_public_token, sync_transactions_for_item

router = APIRouter(prefix="/plaid", tags=["plaid"])


@router.post("/link-token", response_model=LinkTokenResponse)
def create_link_token(db: Session = Depends(get_db)) -> LinkTokenResponse:
    """Create a Link token for the Plaid Link UI."""
    try:
        token = plaid_service.create_link_token("expense-tracker-user-1")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Plaid error: {exc}") from exc
    return LinkTokenResponse(link_token=token)


@router.post("/exchange-token", response_model=ExchangeTokenResponse)
def exchange_token(body: ExchangeTokenRequest, db: Session = Depends(get_db)) -> ExchangeTokenResponse:
    """Exchange Link public token and run initial sync."""
    try:
        item = register_item_from_public_token(db, body.public_token)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ExchangeTokenResponse(item_id=item.item_id)


@router.post("/sync", response_model=SyncResponse)
def sync_transactions(body: SyncRequest | None = None, db: Session = Depends(get_db)) -> SyncResponse:
    """Pull latest transactions and recurring streams from Plaid."""
    q = db.query(PlaidItem).options(joinedload(PlaidItem.accounts))
    if body and body.plaid_item_id:
        q = q.filter(PlaidItem.id == body.plaid_item_id)
    items = q.all()
    if not items:
        raise HTTPException(status_code=404, detail="No connected Plaid items. Connect an account first.")

    added = modified = removed = 0
    synced_ids: list[int] = []
    for item in items:
        a, m, r = sync_transactions_for_item(db, item)
        added += a
        modified += m
        removed += r
        refresh_recurring_streams(db, item)
        synced_ids.append(item.id)

    return SyncResponse(added=added, modified=modified, removed=removed, items_synced=synced_ids)
