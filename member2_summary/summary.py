from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Expense

router = APIRouter()


# API to calculate total expenses
@router.get("/summary")
def get_total_expenses(db: Session = Depends(get_db)):

    total = db.query(func.sum(Expense.amount)).scalar()

    return {
        "total_expenses": float(total or 0)
    }


# API to calculate category-wise expenses
@router.get("/summary/categories")
def get_category_expenses(db: Session = Depends(get_db)):

    results = (
        db.query(Expense.category, func.sum(Expense.amount))
        .group_by(Expense.category)
        .all()
    )

    return {
        "category_expenses": [
            {
                "category": category,
                "total": float(total)
            }
            for category, total in results
        ]
    }