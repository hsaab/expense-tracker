"""Orchestrate Plaid transaction sync and recurring stream persistence."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy.orm import Session, joinedload

from app.models import Account, PlaidItem, RecurringStream, Transaction
from app.services import plaid_service
from app.services.analysis_service import score_recurring_streams


def _parse_tx_date(d) -> date:
    if isinstance(d, date) and not isinstance(d, datetime):
        return d
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, str):
        return date.fromisoformat(d[:10])
    return d


def _tx_category_primary(tx: dict) -> str | None:
    pfc = tx.get("personal_finance_category")
    if isinstance(pfc, dict):
        return pfc.get("primary")
    return None


def _upsert_transaction(db: Session, account_internal_id: int, tx: dict) -> None:
    """Insert or update a transaction row from Plaid transaction dict."""
    tid = tx["transaction_id"]
    existing = db.query(Transaction).filter(Transaction.plaid_transaction_id == tid).one_or_none()
    row = {
        "plaid_transaction_id": tid,
        "account_id": account_internal_id,
        "amount": float(tx.get("amount", 0)),
        "date": _parse_tx_date(tx.get("date")),
        "name": tx.get("name") or "",
        "merchant_name": tx.get("merchant_name"),
        "category_primary": _tx_category_primary(tx),
        "pending": bool(tx.get("pending", False)),
    }
    if existing:
        for k, v in row.items():
            setattr(existing, k, v)
    else:
        db.add(Transaction(**row))


def sync_transactions_for_item(db: Session, item: PlaidItem) -> tuple[int, int, int]:
    """
    Incremental sync for one Plaid Item. Returns (added_count, modified_count, removed_count).
    """
    cursor = item.sync_cursor
    added_total = modified_total = removed_total = 0
    accounts_by_plaid = {a.plaid_account_id: a for a in item.accounts}

    while True:
        page = plaid_service.transactions_sync(item.access_token, cursor)
        for tx in page.get("added") or []:
            aid = tx.get("account_id")
            acc = accounts_by_plaid.get(aid)
            if not acc:
                continue
            _upsert_transaction(db, acc.id, tx)
            added_total += 1
        for tx in page.get("modified") or []:
            aid = tx.get("account_id")
            acc = accounts_by_plaid.get(aid)
            if not acc:
                continue
            _upsert_transaction(db, acc.id, tx)
            modified_total += 1
        for rem in page.get("removed") or []:
            tid = rem.get("transaction_id")
            if tid:
                db.query(Transaction).filter(Transaction.plaid_transaction_id == tid).delete()
                removed_total += 1
        cursor = page.get("next_cursor")
        has_more = page.get("has_more", False)
        if not has_more or not cursor:
            break

    item.sync_cursor = cursor
    db.commit()
    return added_total, modified_total, removed_total


def upsert_accounts_for_item(db: Session, item: PlaidItem, accounts_payload: dict) -> None:
    """Persist Account rows from Plaid accounts/get response."""
    for acc in accounts_payload.get("accounts") or []:
        plaid_aid = acc.get("account_id")
        existing = (
            db.query(Account).filter(Account.plaid_account_id == plaid_aid).one_or_none()
        )
        fields = {
            "plaid_item_id": item.id,
            "plaid_account_id": plaid_aid,
            "name": acc.get("name"),
            "official_name": acc.get("official_name"),
            "mask": acc.get("mask"),
            "subtype": acc.get("subtype"),
        }
        if existing:
            for k, v in fields.items():
                setattr(existing, k, v)
        else:
            db.add(Account(**fields))
    db.commit()


def refresh_recurring_streams(db: Session, item: PlaidItem) -> None:
    """Fetch recurring streams from Plaid and upsert RecurringStream rows."""
    data = plaid_service.transactions_recurring_get(item.access_token)
    accounts_by_plaid = {a.plaid_account_id: a for a in item.accounts}

    def handle_stream(stream: dict) -> None:
        parsed = plaid_service.parse_recurring_stream(stream)
        if not parsed.get("plaid_stream_id"):
            return
        if not parsed.get("is_outflow", True):
            return
        plaid_account_id = stream.get("account_id")
        acc = accounts_by_plaid.get(plaid_account_id)
        if not acc:
            return
        existing = (
            db.query(RecurringStream)
            .filter(RecurringStream.plaid_stream_id == parsed["plaid_stream_id"])
            .one_or_none()
        )
        row_data = {
            "plaid_stream_id": parsed["plaid_stream_id"],
            "account_id": acc.id,
            "merchant_name": parsed["merchant_name"],
            "frequency": parsed["frequency"],
            "average_amount": parsed["average_amount"],
            "last_amount": parsed["last_amount"],
            "last_date": parsed["last_date"],
            "status": parsed["status"],
            "category_primary": parsed["category_primary"],
            "is_outflow": True,
        }
        if existing:
            for k, v in row_data.items():
                setattr(existing, k, v)
        else:
            db.add(RecurringStream(**row_data))

    for stream in data.get("outflow_streams") or []:
        handle_stream(stream)
    db.commit()
    score_recurring_streams(db)


def register_item_from_public_token(db: Session, public_token: str) -> PlaidItem:
    """Exchange token, save Item + Accounts, initial sync."""
    access_token, item_id = plaid_service.exchange_public_token(public_token)
    existing_item = db.query(PlaidItem).filter(PlaidItem.item_id == item_id).one_or_none()
    if existing_item:
        existing_item.access_token = access_token
        item = existing_item
    else:
        item = PlaidItem(item_id=item_id, access_token=access_token)
        db.add(item)
        db.flush()

    info = plaid_service.accounts_get(access_token)
    inst = info.get("item") or {}
    item.institution_id = inst.get("institution_id")
    item.institution_name = item.institution_name or inst.get("institution_name") or inst.get("institution_id")
    db.commit()
    db.refresh(item)

    upsert_accounts_for_item(db, item, info)

    item = (
        db.query(PlaidItem)
        .options(joinedload(PlaidItem.accounts))
        .filter(PlaidItem.id == item.id)
        .one()
    )

    sync_transactions_for_item(db, item)
    refresh_recurring_streams(db, item)
    return item
