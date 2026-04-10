"""Unit tests for rogue scoring helpers (via public score function)."""

from datetime import date, timedelta

from app.models import Account, PlaidItem, RecurringStream
from app.services.analysis_service import build_rogue_expense_items, score_recurring_streams


def test_score_recurring_streams_overlap(db_session):
    item = PlaidItem(item_id="itm_1", access_token="tok")
    db_session.add(item)
    db_session.commit()
    acc = Account(plaid_item_id=item.id, plaid_account_id="acc_1", name="Card", mask="1234")
    db_session.add(acc)
    db_session.commit()

    # Two entertainment subscriptions => overlap penalty
    for i in range(2):
        db_session.add(
            RecurringStream(
                plaid_stream_id=f"str_{i}",
                account_id=acc.id,
                merchant_name=f"Service {i}",
                frequency="MONTHLY",
                average_amount=10.0,
                last_amount=10.0,
                last_date=date.today(),
                status="MATURE",
                category_primary="ENTERTAINMENT",
                is_outflow=True,
            )
        )
    db_session.commit()

    score_recurring_streams(db_session)
    streams = db_session.query(RecurringStream).all()
    assert all(s.rogue_score is not None for s in streams)
    assert max(s.rogue_score for s in streams) >= 15


def test_build_rogue_expense_items_stale(db_session):
    item = PlaidItem(item_id="itm_2", access_token="tok")
    db_session.add(item)
    db_session.commit()
    acc = Account(plaid_item_id=item.id, plaid_account_id="acc_2", name="Card", mask="9999")
    db_session.add(acc)
    db_session.commit()

    # Micro-charge (25) + stale recency (25) => score ≥ 40 so it appears in rogue list.
    db_session.add(
        RecurringStream(
            plaid_stream_id="str_x",
            account_id=acc.id,
            merchant_name="Old Sub",
            frequency="MONTHLY",
            average_amount=7.0,
            last_amount=7.0,
            last_date=date.today() - timedelta(days=100),
            status="MATURE",
            category_primary="GENERAL_MERCHANDISE",
            is_outflow=True,
        )
    )
    db_session.commit()
    score_recurring_streams(db_session)

    items, _savings = build_rogue_expense_items(db_session)
    # Alert type is last-match in the analyzer; micro-charge overrides stale for small amounts.
    assert items and items[0]["alert_type"] in ("micro_charge", "stale")
    assert any("days" in r.lower() or "overlook" in r.lower() for r in items[0]["reasons"])
