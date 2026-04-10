"""Seed realistic demo data for two Chase credit cards without Plaid."""

from __future__ import annotations

import random
import uuid
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models import Account, PlaidItem, RecurringStream, Transaction
from app.services.analysis_service import score_recurring_streams

_MERCHANTS = [
    ("Whole Foods Market", "FOOD_AND_DRINK", 42.0, 95.0),
    ("Amazon.com", "GENERAL_MERCHANDISE", 12.0, 250.0),
    ("Uber", "TRANSPORTATION", 8.0, 45.0),
    ("Shell Gas", "TRANSPORTATION", 35.0, 70.0),
    ("Target", "GENERAL_MERCHANDISE", 15.0, 120.0),
    ("Starbucks", "FOOD_AND_DRINK", 4.5, 9.0),
    ("Chipotle", "FOOD_AND_DRINK", 10.0, 18.0),
    ("CVS Pharmacy", "GENERAL_MERCHANDISE", 5.0, 60.0),
    ("Trader Joe's", "FOOD_AND_DRINK", 25.0, 85.0),
    ("Home Depot", "GENERAL_MERCHANDISE", 20.0, 300.0),
    ("DoorDash", "FOOD_AND_DRINK", 15.0, 55.0),
    ("Costco", "GENERAL_MERCHANDISE", 50.0, 250.0),
    ("Delta Airlines", "TRAVEL", 180.0, 650.0),
    ("Airbnb", "TRAVEL", 120.0, 350.0),
    ("Lululemon", "GENERAL_MERCHANDISE", 60.0, 150.0),
    ("Apple Store", "GENERAL_MERCHANDISE", 30.0, 200.0),
    ("Walgreens", "GENERAL_MERCHANDISE", 8.0, 40.0),
    ("Lyft", "TRANSPORTATION", 10.0, 40.0),
]

_SUBSCRIPTIONS = [
    ("Netflix", "ENTERTAINMENT", 15.49, "MONTHLY"),
    ("Spotify", "ENTERTAINMENT", 10.99, "MONTHLY"),
    ("Hulu", "ENTERTAINMENT", 17.99, "MONTHLY"),
    ("Disney+", "ENTERTAINMENT", 13.99, "MONTHLY"),
    ("Apple iCloud+", "SOFTWARE_AND_APPS", 2.99, "MONTHLY"),
    ("Adobe Creative Cloud", "SOFTWARE_AND_APPS", 54.99, "MONTHLY"),
    ("ChatGPT Plus", "SOFTWARE_AND_APPS", 20.00, "MONTHLY"),
    ("YouTube Premium", "ENTERTAINMENT", 13.99, "MONTHLY"),
    ("Equinox Gym", "GYM_AND_FITNESS", 220.00, "MONTHLY"),
    ("Planet Fitness", "GYM_AND_FITNESS", 25.00, "MONTHLY"),
    ("Google One", "SOFTWARE_AND_APPS", 2.99, "MONTHLY"),
    ("Dropbox Plus", "SOFTWARE_AND_APPS", 11.99, "MONTHLY"),
    ("New York Times", "GENERAL_SERVICES", 4.25, "MONTHLY"),
    ("Calm App", "PERSONAL_CARE", 6.99, "MONTHLY"),
    ("Duolingo Plus", "SOFTWARE_AND_APPS", 7.99, "MONTHLY"),
]


def _rand_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(0, delta)))


def seed_demo_data(db: Session) -> dict:
    """
    Populate the DB with two fake Chase cards, ~180 transactions, and 10-15 subscriptions.
    Returns summary counts.
    """
    existing = db.query(PlaidItem).filter(PlaidItem.item_id.like("demo_%")).count()
    if existing:
        return {"status": "already_seeded", "items": existing}

    today = date.today()
    six_months_ago = today - timedelta(days=180)

    # Two Chase card Items
    items_created = []
    for idx, (inst_name, mask) in enumerate(
        [("Chase Sapphire Preferred", "4891"), ("Chase Freedom Unlimited", "7623")]
    ):
        item = PlaidItem(
            item_id=f"demo_{uuid.uuid4().hex[:12]}",
            access_token="demo_no_plaid",
            institution_id="ins_3",
            institution_name="Chase",
        )
        db.add(item)
        db.flush()
        acc = Account(
            plaid_item_id=item.id,
            plaid_account_id=f"demo_acc_{uuid.uuid4().hex[:8]}",
            name=inst_name,
            official_name=inst_name,
            mask=mask,
            subtype="credit card",
        )
        db.add(acc)
        db.flush()
        items_created.append((item, acc))

    tx_count = 0
    for item, acc in items_created:
        for _ in range(random.randint(80, 100)):
            merchant, cat, lo, hi = random.choice(_MERCHANTS)
            amt = round(random.uniform(lo, hi), 2)
            dt = _rand_date(six_months_ago, today)
            db.add(
                Transaction(
                    plaid_transaction_id=f"demo_tx_{uuid.uuid4().hex[:10]}",
                    account_id=acc.id,
                    amount=amt,
                    date=dt,
                    name=merchant,
                    merchant_name=merchant,
                    category_primary=cat,
                    pending=False,
                )
            )
            tx_count += 1

    sub_count = 0
    chosen_subs = random.sample(_SUBSCRIPTIONS, k=random.randint(10, 14))
    for name, cat, base_amt, freq in chosen_subs:
        acc = random.choice(items_created)[1]
        price_drift = round(base_amt * random.uniform(0.95, 1.12), 2)
        days_ago = random.randint(5, 45)
        stream = RecurringStream(
            plaid_stream_id=f"demo_str_{uuid.uuid4().hex[:10]}",
            account_id=acc.id,
            merchant_name=name,
            frequency=freq,
            average_amount=base_amt,
            last_amount=price_drift,
            last_date=today - timedelta(days=days_ago),
            status="MATURE",
            category_primary=cat,
            is_outflow=True,
        )
        db.add(stream)
        sub_count += 1

    # Add a couple of stale / forgotten micro-charges
    stale_acc = items_created[0][1]
    for name, amt, days in [
        ("Some Old SaaS", 3.99, 95),
        ("Forgot-This-App", 1.49, 110),
    ]:
        db.add(
            RecurringStream(
                plaid_stream_id=f"demo_str_{uuid.uuid4().hex[:10]}",
                account_id=stale_acc.id,
                merchant_name=name,
                frequency="MONTHLY",
                average_amount=amt,
                last_amount=amt,
                last_date=today - timedelta(days=days),
                status="MATURE",
                category_primary="SOFTWARE_AND_APPS",
                is_outflow=True,
            )
        )
        sub_count += 1

    db.commit()
    score_recurring_streams(db)

    return {
        "status": "seeded",
        "accounts": len(items_created),
        "transactions": tx_count,
        "subscriptions": sub_count,
    }
