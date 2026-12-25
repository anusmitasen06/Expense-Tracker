from datetime import date as Date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExpenseCreate(BaseModel):
    """Request body for creating or fully replacing an expense."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category: str = Field(min_length=1, max_length=100)
    date: Date
    description: str | None = Field(default=None, max_length=500)

    @field_validator("date", mode="before")
    @classmethod
    def validate_date(cls, value):
        # Pydantic also accepts Unix timestamps by default. Require calendar dates.
        if type(value) is Date:
            parsed = value
        elif isinstance(value, str) and len(value) == 10:
            parsed = Date.fromisoformat(value)
            if parsed.isoformat() != value:
                raise ValueError("Use YYYY-MM-DD")
        else:
            raise ValueError("Use YYYY-MM-DD")

        if parsed > Date.today():
            raise ValueError("Expense date cannot be in the future")
        return parsed


class ExpenseResponse(BaseModel):
    """Keep existing database rows readable and amounts numeric in JSON."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: float
    category: str
    date: Date
    description: str | None = None
