"""Top-level rogue expense listing (plan route: GET /api/rogue-expenses)."""

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas import RogueExpenseItem, RogueListResponse, UnusualTransactionAlert
from app.services.analysis_service import build_rogue_expense_items, transaction_amount_outliers

router = APIRouter(tags=["rogue"])


@router.get("/rogue-expenses", response_model=RogueListResponse)
def get_rogue_expenses(db=Depends(get_db)) -> RogueListResponse:
    items_raw, savings = build_rogue_expense_items(db)
    spikes = transaction_amount_outliers(db, top_n=15)
    return RogueListResponse(
        items=[RogueExpenseItem(**x) for x in items_raw],
        unusual_transactions=[UnusualTransactionAlert(**x) for x in spikes],
        potential_monthly_savings_total=round(savings, 2),
    )
