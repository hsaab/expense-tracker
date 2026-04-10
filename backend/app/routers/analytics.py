"""Spend summaries, trends, and rogue expense alerts."""

from fastapi import APIRouter, Depends

from app.database import get_db
from app.models import RecurringStream
from app.schemas import (
    AnalyticsSummary,
    AnalyticsTrendsResponse,
    CategorySpend,
    DashboardQuickStats,
    MonthlyTrendPoint,
    RogueExpenseItem,
    RogueListResponse,
    UnusualTransactionAlert,
)
from app.services.analysis_service import (
    build_rogue_expense_items,
    category_breakdown_30d,
    monthly_trend,
    spend_totals_compare,
    transaction_amount_outliers,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def analytics_summary(db=Depends(get_db)) -> AnalyticsSummary:
    cur, prev = spend_totals_compare(db)
    by_cat = category_breakdown_30d(db)
    sub_count = db.query(RecurringStream).count()
    rogue_items, savings = build_rogue_expense_items(db)
    rogue_n = sum(1 for r in rogue_items if r["rogue_score"] >= 60)
    mom = None
    if prev > 0:
        mom = round(100 * (cur - prev) / prev, 1)
    return AnalyticsSummary(
        total_spend_30d=round(cur, 2),
        total_spend_prev_30d=round(prev, 2),
        mom_change_percent=mom,
        by_category=[CategorySpend(**x) for x in by_cat],
        subscription_count=sub_count,
        rogue_flagged_count=rogue_n,
        potential_monthly_savings=round(savings, 2),
    )


@router.get("/trends", response_model=AnalyticsTrendsResponse)
def analytics_trends(db=Depends(get_db)) -> AnalyticsTrendsResponse:
    pts = monthly_trend(db, months=6)
    return AnalyticsTrendsResponse(points=[MonthlyTrendPoint(**p) for p in pts])


@router.get("/dashboard", response_model=DashboardQuickStats)
def dashboard_quick(db=Depends(get_db)) -> DashboardQuickStats:
    cur, _prev = spend_totals_compare(db)
    sub_count = db.query(RecurringStream).count()
    rogue_items, savings = build_rogue_expense_items(db)
    rogue_n = sum(1 for r in rogue_items if r["rogue_score"] >= 60)
    return DashboardQuickStats(
        total_spend_30d=round(cur, 2),
        subscription_count=sub_count,
        rogue_count=rogue_n,
        potential_monthly_savings=round(savings, 2),
    )


# Rogue expenses mounted at top-level /api/rogue-expenses in main
