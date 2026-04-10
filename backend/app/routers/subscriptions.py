"""Recurring subscriptions and user decisions."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Account, RecurringStream, SubscriptionDecision
from app.schemas import SubscriptionOut, SubscriptionPatch

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


def _to_out(db: Session, s: RecurringStream) -> SubscriptionOut:
    acc = db.query(Account).filter(Account.id == s.account_id).one()
    dec = db.query(SubscriptionDecision).filter(SubscriptionDecision.recurring_stream_id == s.id).one_or_none()
    return SubscriptionOut(
        id=s.id,
        plaid_stream_id=s.plaid_stream_id,
        account_id=s.account_id,
        merchant_name=s.merchant_name,
        frequency=s.frequency,
        average_amount=s.average_amount,
        last_amount=s.last_amount,
        last_date=s.last_date,
        status=s.status,
        category_primary=s.category_primary,
        rogue_score=s.rogue_score,
        decision=dec.decision if dec else None,
        account_mask=acc.mask,
    )


@router.get("", response_model=list[SubscriptionOut])
def list_subscriptions(db: Session = Depends(get_db)) -> list[SubscriptionOut]:
    """Detected recurring charges (subscriptions)."""
    streams = db.query(RecurringStream).order_by(RecurringStream.rogue_score.desc()).all()
    return [_to_out(db, s) for s in streams]


@router.patch("/{stream_id}", response_model=SubscriptionOut)
def patch_subscription(stream_id: int, body: SubscriptionPatch, db: Session = Depends(get_db)) -> SubscriptionOut:
    """Mark subscription as keep, cancel, or review."""
    s = db.query(RecurringStream).filter(RecurringStream.id == stream_id).one_or_none()
    if not s:
        raise HTTPException(status_code=404, detail="Subscription stream not found")
    existing = (
        db.query(SubscriptionDecision).filter(SubscriptionDecision.recurring_stream_id == s.id).one_or_none()
    )
    if existing:
        existing.decision = body.decision
    else:
        db.add(SubscriptionDecision(recurring_stream_id=s.id, decision=body.decision))
    db.commit()
    db.refresh(s)
    return _to_out(db, s)
