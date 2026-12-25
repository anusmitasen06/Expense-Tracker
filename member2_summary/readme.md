# Member 2 – Database and Summary Calculations

## Project
Club Expense Tracker

## Responsibilities
Implemented database operations and summary calculations for the expense tracker project.

## Features Implemented
- SQLite database setup.
- Expense table creation using SQLAlchemy.
- Adding expenses to the database.
- Viewing stored expenses.
- Deleting expenses.
- Calculating total expenses.
- Calculating category-wise expenses.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/summary` | Calculates total expenses |
| GET | `/summary/categories` | Calculates category-wise expenses |

## Technologies Used
- Python
- FastAPI
- SQLAlchemy
- SQLite

## Testing Performed
- Tested total expense calculation.
- Tested category-wise expense calculation.
- Verified summary updates after adding an expense.
- Verified summary updates after deleting an expense.

## Integration
The summary implementation is maintained separately for now and will be integrated with the team's main application during the integration phase.