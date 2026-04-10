"""SQLAlchemy ORM models."""

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PlaidItem(Base):
    """A connected Plaid Item (bank login) — may include multiple accounts."""

    __tablename__ = "plaid_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    access_token: Mapped[str] = mapped_column(Text, nullable=False)
    institution_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    institution_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    sync_cursor: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    accounts: Mapped[list["Account"]] = relationship("Account", back_populates="plaid_item", cascade="all, delete-orphan")


class Account(Base):
    """A single account (e.g. one Chase credit card) under a Plaid Item."""

    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plaid_item_id: Mapped[int] = mapped_column(ForeignKey("plaid_items.id", ondelete="CASCADE"), index=True)
    plaid_account_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    official_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    mask: Mapped[str | None] = mapped_column(String(32), nullable=True)
    subtype: Mapped[str | None] = mapped_column(String(64), nullable=True)
    nickname: Mapped[str | None] = mapped_column(String(128), nullable=True)

    plaid_item: Mapped["PlaidItem"] = relationship("PlaidItem", back_populates="accounts")
    transactions: Mapped[list["Transaction"]] = relationship("Transaction", back_populates="account")


class Transaction(Base):
    """Synced transaction from Plaid."""

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plaid_transaction_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(512), nullable=False)
    merchant_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    category_primary: Mapped[str | None] = mapped_column(String(128), nullable=True)
    pending: Mapped[bool] = mapped_column(Boolean, default=False)

    account: Mapped["Account"] = relationship("Account", back_populates="transactions")


class RecurringStream(Base):
    """Recurring outflow stream from Plaid /transactions/recurring/get."""

    __tablename__ = "recurring_streams"
    __table_args__ = (UniqueConstraint("plaid_stream_id", name="uq_plaid_stream_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plaid_stream_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    merchant_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    frequency: Mapped[str | None] = mapped_column(String(64), nullable=True)
    average_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    category_primary: Mapped[str | None] = mapped_column(String(128), nullable=True)
    is_outflow: Mapped[bool] = mapped_column(Boolean, default=True)
    rogue_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    account: Mapped["Account"] = relationship("Account")
    decision: Mapped["SubscriptionDecision | None"] = relationship(
        "SubscriptionDecision", back_populates="stream", uselist=False
    )


class SubscriptionDecision(Base):
    """User choice for a recurring stream."""

    __tablename__ = "subscription_decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recurring_stream_id: Mapped[int] = mapped_column(
        ForeignKey("recurring_streams.id", ondelete="CASCADE"), unique=True, index=True
    )
    decision: Mapped[str] = mapped_column(String(32), nullable=False)  # keep | cancel | review

    stream: Mapped["RecurringStream"] = relationship("RecurringStream", back_populates="decision")
