from importlib.util import find_spec
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from member2_summary.summary import router as summary_router
import models
from database import engine
from expenses import router as expenses_router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Club Expense Tracker")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(
    expenses_router,
    prefix="/expenses",
    tags=["Expenses"]
)

# Member 2's folder arrives with the database-summary branch.
# Once both branches merge, the import and registration can be unconditional.
if find_spec("member2_summary") is not None:
    from member2_summary.summary import router as summary_router

    app.include_router(summary_router, tags=["Summary"])


@app.get("/")
def home():
    return {"message": "Club Expense Tracker API is running!"}
