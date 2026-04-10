"""Pydantic request/response schemas."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# --- Plaid ---
class LinkTokenResponse(BaseModel):
    link_token: str


class ExchangeTokenRequest(BaseModel):
    public_token: str


class ExchangeTokenResponse(BaseModel):
    item_id: str
    message: str = "connected"


class SyncRequest(BaseModel):
    plaid_item_id: int | None = Field(None, description="Sync a single item; omit to sync all")


class SyncResponse(BaseModel):
    added: int
    modified: int
    removed: int
    items_synced: list[int]


# --- Accounts ---
class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plaid_account_id: str
    name: str | None
    mask: str | None
    subtype: str | None
    nickname: str | None
    institution_name: str | None
    plaid_item_id: int


# --- Transactions ---
class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plaid_transaction_id: str
    account_id: int
    amount: float
    date: date
    name: str
    merchant_name: str | None
    category_primary: str | None
    pending: bool
    account_mask: str | None = None


class TransactionListResponse(BaseModel):
    items: list[TransactionOut]
    total: int
    page: int
    page_size: int


# --- Subscriptions / recurring ---
class SubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plaid_stream_id: str
    account_id: int
    merchant_name: str | None
    frequency: str | None
    average_amount: float | None
    last_amount: float | None
    last_date: date | None
    status: str | None
    category_primary: str | None
    rogue_score: int | None
    decision: Literal["keep", "cancel", "review"] | None = None
    account_mask: str | None = None


class SubscriptionPatch(BaseModel):
    decision: Literal["keep", "cancel", "review"]


# --- Rogue / analytics ---
class RogueExpenseItem(BaseModel):
    recurring_stream_id: int
    merchant_name: str | None
    rogue_score: int
    reasons: list[str]
    recommendation: str
    potential_monthly_savings: float | None = None
    alert_type: Literal["price_increase", "duplicate_category", "micro_charge", "stale", "high_score"]


class UnusualTransactionAlert(BaseModel):
    transaction_id: int
    amount: float
    merchant: str | None
    date: str
    category: str | None
    detail: str


class RogueListResponse(BaseModel):
    items: list[RogueExpenseItem]
    unusual_transactions: list[UnusualTransactionAlert]
    potential_monthly_savings_total: float


class CategorySpend(BaseModel):
    category: str
    amount: float
    percent: float


class AnalyticsSummary(BaseModel):
    total_spend_30d: float
    total_spend_prev_30d: float
    mom_change_percent: float | None
    by_category: list[CategorySpend]
    subscription_count: int
    rogue_flagged_count: int
    potential_monthly_savings: float


class MonthlyTrendPoint(BaseModel):
    month: str  # YYYY-MM
    amount: float


class AnalyticsTrendsResponse(BaseModel):
    points: list[MonthlyTrendPoint]


class DashboardQuickStats(BaseModel):
    total_spend_30d: float
    subscription_count: int
    rogue_count: int
    potential_monthly_savings: float
