
from pydantic import BaseModel, ConfigDict, Field
from datetime import date


class ExpenseCreate(BaseModel):

    title: str = Field(min_length=1)

    amount: float = Field(gt=0)

    category: str

    date: date

    description: str | None = None


class ExpenseResponse(ExpenseCreate):

    id: int

    model_config = ConfigDict(from_attributes=True)
