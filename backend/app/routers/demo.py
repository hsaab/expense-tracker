"""Demo data seeding endpoint — works without Plaid credentials."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.seed_demo import seed_demo_data

router = APIRouter(prefix="/demo", tags=["demo"])


@router.post("/seed")
def seed(db: Session = Depends(get_db)) -> dict:
    """Populate the DB with realistic mock Chase data for demo purposes."""
    return seed_demo_data(db)
