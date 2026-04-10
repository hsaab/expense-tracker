from datetime import date

from app.models import Account, PlaidItem, RecurringStream


def test_patch_subscription_decision(client, db_session):
    item = PlaidItem(item_id="itm_api", access_token="tok")
    db_session.add(item)
    db_session.commit()
    acc = Account(plaid_item_id=item.id, plaid_account_id="acc_api", name="Card", mask="4242")
    db_session.add(acc)
    db_session.commit()
    stream = RecurringStream(
        plaid_stream_id="str_api",
        account_id=acc.id,
        merchant_name="TestCo",
        frequency="MONTHLY",
        average_amount=9.99,
        last_amount=9.99,
        last_date=date.today(),
        status="MATURE",
        category_primary="SOFTWARE_AND_APPS",
        is_outflow=True,
        rogue_score=10,
    )
    db_session.add(stream)
    db_session.commit()

    r = client.patch(f"/api/subscriptions/{stream.id}", json={"decision": "review"})
    assert r.status_code == 200
    data = r.json()
    assert data["decision"] == "review"
