"""Rogue expense scoring and spend analytics."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from datetime import date, timedelta
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import RecurringStream, Transaction

# Categories where multiple parallel subscriptions are suspicious (overlap).
_OVERLAP_CATEGORIES = frozenset(
    {
        "ENTERTAINMENT",
        "GENERAL_SERVICES",
        "SOFTWARE_AND_APPS",
        "PERSONAL_CARE",
        "GYM_AND_FITNESS",
    }
)


def _days_since(d: date | None) -> int:
    if d is None:
        return 999
    return max(0, (date.today() - d).days)


def _recency_score(days: int) -> int:
    """Older last charge => higher score (0-25)."""
    if days <= 35:
        return 0
    if days <= 60:
        return 8
    if days <= 90:
        return 15
    return 25


def _amount_anomaly_score(avg: float | None, last: float | None) -> int:
    """Detect price increases vs average (0-25)."""
    if avg is None or last is None or avg <= 0:
        return 0
    delta = (last - avg) / avg
    if delta <= 0.05:
        return 0
    if delta <= 0.15:
        return 10
    if delta <= 0.35:
        return 18
    return 25


def _micro_charge_score(amount: float | None) -> int:
    """Small recurring charges easy to miss (0-25)."""
    if amount is None:
        return 0
    a = abs(amount)
    if 1.0 <= a <= 10.0:
        return 25
    if a < 1.0:
        return 15
    return 0


def _overlap_score(category: str | None, streams_in_category: int) -> int:
    """Multiple outflows in same PFC primary (0-25)."""
    if not category or category not in _OVERLAP_CATEGORIES:
        return 0
    if streams_in_category >= 3:
        return 25
    if streams_in_category == 2:
        return 15
    return 0


def score_recurring_streams(db: Session) -> None:
    """Recompute rogue_score for all recurring streams."""
    streams: Sequence[RecurringStream] = db.query(RecurringStream).all()
    by_cat: dict[str, int] = defaultdict(int)
    for s in streams:
        if s.category_primary:
            by_cat[s.category_primary] += 1

    for s in streams:
        days = _days_since(s.last_date)
        r = _recency_score(days)
        a = _amount_anomaly_score(s.average_amount, s.last_amount)
        m = _micro_charge_score(s.last_amount or s.average_amount)
        o = _overlap_score(s.category_primary, by_cat.get(s.category_primary or "", 0))
        s.rogue_score = min(100, r + a + m + o)
    db.commit()


def build_rogue_expense_items(db: Session) -> tuple[list[dict[str, Any]], float]:
    """Build list of rogue alerts and estimated monthly savings."""
    streams = db.query(RecurringStream).all()
    by_cat: dict[str, int] = defaultdict(int)
    for s in streams:
        if s.category_primary:
            by_cat[s.category_primary] += 1

    items: list[dict[str, Any]] = []
    savings_total = 0.0

    for s in streams:
        if not s.rogue_score or s.rogue_score < 40:
            continue
        reasons: list[str] = []
        alert_type: str = "high_score"
        days = _days_since(s.last_date)

        if days > 60:
            reasons.append(f"No charge in {days} days — possible forgotten subscription")
            alert_type = "stale"
        avg, last = s.average_amount, s.last_amount
        if avg and last and last > avg * 1.05:
            reasons.append("Recent charge is higher than your historical average")
            alert_type = "price_increase"
        a = abs(last or avg or 0)
        if 1.0 <= a <= 10.0:
            reasons.append("Small recurring amount — easy to overlook on statements")
            alert_type = "micro_charge"
        cat = s.category_primary
        if cat and by_cat.get(cat, 0) >= 2 and cat in _OVERLAP_CATEGORIES:
            reasons.append(f"Multiple subscriptions in category {cat.replace('_', ' ').title()}")
            alert_type = "duplicate_category"

        if not reasons:
            reasons.append("Combined risk score suggests a manual review")

        monthly = _estimate_monthly_cost(s)
        if s.rogue_score >= 60 and monthly:
            savings_total += monthly

        items.append(
            {
                "recurring_stream_id": s.id,
                "merchant_name": s.merchant_name,
                "rogue_score": s.rogue_score,
                "reasons": reasons,
                "recommendation": "Review this charge and cancel in your Chase account if unused.",
                "potential_monthly_savings": monthly,
                "alert_type": alert_type,
            }
        )

    items.sort(key=lambda x: x["rogue_score"], reverse=True)
    return items, savings_total


def _estimate_monthly_cost(s: RecurringStream) -> float | None:
    """Rough monthly equivalent from Plaid frequency + amounts."""
    amt = abs(s.last_amount or s.average_amount or 0)
    if amt <= 0:
        return None
    freq = (s.frequency or "").upper()
    if "WEEK" in freq:
        return amt * 4.33
    if "BIWEEK" in freq or "BI_WEEK" in freq:
        return amt * 2.17
    if "MONTH" in freq or freq == "MONTHLY":
        return amt
    if "YEAR" in freq or "ANNUAL" in freq:
        return amt / 12
    return amt  # default treat as monthly-ish


def category_breakdown_30d(db: Session) -> list[dict[str, Any]]:
    """Spend by personal_finance primary category, last 30 days."""
    start = date.today() - timedelta(days=30)
    rows = (
        db.query(Transaction.category_primary, func.sum(Transaction.amount))
        .filter(Transaction.date >= start, Transaction.pending.is_(False))
        .group_by(Transaction.category_primary)
        .all()
    )
    total = sum(float(r[1] or 0) for r in rows) or 1.0
    out = []
    for cat, amt in rows:
        c = cat or "UNCATEGORIZED"
        val = float(amt or 0)
        out.append({"category": c, "amount": val, "percent": round(100 * val / total, 1)})
    out.sort(key=lambda x: x["amount"], reverse=True)
    return out


def monthly_trend(db: Session, months: int = 6) -> list[dict[str, Any]]:
    """Aggregate spend by calendar month."""
    start = date.today().replace(day=1)
    for _ in range(months - 1):
        if start.month == 1:
            start = start.replace(year=start.year - 1, month=12)
        else:
            start = start.replace(month=start.month - 1)

    ym = func.strftime("%Y-%m", Transaction.date)
    rows = (
        db.query(ym, func.sum(Transaction.amount))
        .filter(Transaction.date >= start, Transaction.pending.is_(False))
        .group_by(ym)
        .order_by(ym)
        .all()
    )
    return [{"month": r[0], "amount": float(r[1] or 0)} for r in rows]


def spend_totals_compare(db: Session) -> tuple[float, float]:
    """Total spend last 30d vs previous 30d."""
    today = date.today()
    a_start = today - timedelta(days=30)
    b_start = today - timedelta(days=60)
    q = (
        db.query(Transaction.amount)
        .filter(Transaction.date >= a_start, Transaction.date <= today, Transaction.pending.is_(False))
        .all()
    )
    cur = sum(float(t[0] or 0) for t in q)
    q2 = (
        db.query(Transaction.amount)
        .filter(Transaction.date >= b_start, Transaction.date < a_start, Transaction.pending.is_(False))
        .all()
    )
    prev = sum(float(t[0] or 0) for t in q2)
    return cur, prev


def transaction_amount_outliers(db: Session, top_n: int = 20) -> list[dict[str, Any]]:
    """Flag unusually large one-time transactions vs category median (heuristic)."""
    start = date.today() - timedelta(days=90)
    txs = (
        db.query(Transaction)
        .filter(Transaction.date >= start, Transaction.pending.is_(False))
        .order_by(Transaction.amount.desc())
        .limit(200)
        .all()
    )
    by_cat: dict[str | None, list[float]] = defaultdict(list)
    for t in txs:
        by_cat[t.category_primary].append(float(t.amount))

    def median(vals: list[float]) -> float:
        s = sorted(vals)
        if not s:
            return 0.0
        m = len(s) // 2
        return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2

    alerts = []
    for t in txs:
        cat = t.category_primary
        vals = by_cat.get(cat) or []
        med = median(vals)
        amt = float(t.amount)
        if med > 0 and amt >= med * 3 and amt >= 100:
            alerts.append(
                {
                    "type": "unusual_spike",
                    "transaction_id": t.id,
                    "amount": amt,
                    "merchant": t.merchant_name or t.name,
                    "date": t.date.isoformat(),
                    "category": cat,
                    "detail": f"Amount is much higher than typical for this category (median ~{med:.0f})",
                }
            )
    alerts.sort(key=lambda x: x["amount"], reverse=True)
    return alerts[:top_n]
