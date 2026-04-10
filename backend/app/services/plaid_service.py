"""Wrappers around Plaid HTTP API for Link, transactions, and recurring streams."""

from __future__ import annotations

from datetime import date, datetime

from plaid.api import plaid_api
from plaid.model.country_code import CountryCode
from plaid.model.accounts_get_request import AccountsGetRequest
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.products import Products
from plaid.model.transactions_recurring_get_request import TransactionsRecurringGetRequest
from plaid.model.transactions_sync_request import TransactionsSyncRequest

from app.config import get_settings
from app.services.plaid_client import get_plaid_api


def _as_dict(resp) -> dict:
    """Normalize Plaid SDK response objects to plain dicts."""
    if hasattr(resp, "to_dict"):
        return resp.to_dict()
    return dict(resp)


def create_link_token(client_user_id: str) -> str:
    """Create a Link token for Plaid Link (frontend)."""
    settings = get_settings()
    if not (settings.plaid_client_id and settings.plaid_secret):
        raise ValueError(
            "Missing PLAID_CLIENT_ID or PLAID_SECRET. Copy backend/.env.example to backend/.env and add your Plaid keys."
        )
    # Only `transactions` in Link — many Plaid apps do not have `recurring_transactions`
    # enabled; recurring streams still come from /transactions/recurring/get with Transactions.
    client: plaid_api.PlaidApi = get_plaid_api()
    request = LinkTokenCreateRequest(
        products=[Products("transactions")],
        client_name="Chase Expense Tracker",
        country_codes=[CountryCode("US")],
        language="en",
        user=LinkTokenCreateRequestUser(client_user_id=client_user_id),
    )
    response = _as_dict(client.link_token_create(request))
    return response["link_token"]


def accounts_get(access_token: str) -> dict:
    """Fetch accounts for an Item."""
    client: plaid_api.PlaidApi = get_plaid_api()
    request = AccountsGetRequest(access_token=access_token)
    return _as_dict(client.accounts_get(request))


def exchange_public_token(public_token: str) -> tuple[str, str]:
    """Exchange public token for access token and item id."""
    client: plaid_api.PlaidApi = get_plaid_api()
    request = ItemPublicTokenExchangeRequest(public_token=public_token)
    response = _as_dict(client.item_public_token_exchange(request))
    return response["access_token"], response["item_id"]


def transactions_sync(access_token: str, cursor: str | None) -> dict:
    """Call /transactions/sync (single page)."""
    client: plaid_api.PlaidApi = get_plaid_api()
    body: dict = {"access_token": access_token}
    if cursor:
        body["cursor"] = cursor
    request = TransactionsSyncRequest(**body)
    return _as_dict(client.transactions_sync(request))


def transactions_recurring_get(access_token: str) -> dict:
    """Call /transactions/recurring/get."""
    client: plaid_api.PlaidApi = get_plaid_api()
    request = TransactionsRecurringGetRequest(access_token=access_token)
    return _as_dict(client.transactions_recurring_get(request))


def _to_date(d) -> date | None:
    if d is None:
        return None
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    return date.fromisoformat(str(d)[:10])


def _amount_field(val) -> float | None:
    """Plaid wraps amounts in {'amount': ...}; dicts from to_dict() match this."""
    if val is None:
        return None
    if isinstance(val, dict):
        return float(val.get("amount", 0))
    if isinstance(val, (int, float)):
        return float(val)
    amt = getattr(val, "amount", None)
    return float(amt) if amt is not None else None


def _freq_str(freq) -> str | None:
    if freq is None:
        return None
    if isinstance(freq, str):
        return freq
    return getattr(freq, "value", str(freq))


def _status_str(status) -> str | None:
    if status is None:
        return None
    if isinstance(status, str):
        return status
    return getattr(status, "value", str(status))


def parse_recurring_stream(stream: dict) -> dict:
    """Normalize a Plaid TransactionStream (dict) to DB column values."""
    pfc = stream.get("personal_finance_category") or {}
    primary = pfc.get("primary") if isinstance(pfc, dict) else None
    return {
        "plaid_stream_id": stream.get("stream_id"),
        "merchant_name": stream.get("merchant_name") or stream.get("description"),
        "frequency": _freq_str(stream.get("frequency")),
        "average_amount": _amount_field(stream.get("average_amount")),
        "last_amount": _amount_field(stream.get("last_amount")),
        "last_date": _to_date(stream.get("last_date")),
        "status": _status_str(stream.get("status")),
        "category_primary": primary,
        "is_outflow": True,
    }
