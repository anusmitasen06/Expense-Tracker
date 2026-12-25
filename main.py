from fastapi import FastAPI
from member2_summary.summary import router as summary_router
import models
from database import engine
from expenses import router as expenses_router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Club Expense Tracker")

app.include_router(
    expenses_router,
    prefix="/expenses",
    tags=["Expenses"]
)
app.include_router(summary_router)

@app.get("/")
def home():
    return {"message": "Club Expense Tracker API is running!"}