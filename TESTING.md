# Club Expense Tracker tests

## Run the tests

From the repository root with Python 3.12, use a fresh virtual environment. In Windows PowerShell run

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\venv\Scripts\python.exe -m pytest -q -rs
```

On macOS or Linux use `python3 -m venv venv` and replace the Windows Python path with `venv/bin/python`.

The tests start FastAPI in process. Each test uses a fresh SQLite database in memory. The client fixture redirects the startup engine and request sessions before importing main. No running server or existing expenses.db is needed.

| Files present | Expected result |
| --- | --- |
| Validation branch alone | 41 passed, 3 summary checks skipped |
| With Member 2's member2_summary/summary.py from database-summary | 44 passed |

After both branches land, remove the temporary folder check in main.py and the skip in the summary_client fixture together. A missing router should then fail the build.

## GitHub Actions and coverage

Push to validation-testing or main, or open or update a pull request targeting main, to run the workflow on a branch that includes it. Open **Actions → API tests and coverage** and select the run. The job uses Python 3.12 on Ubuntu and read-only repository permissions. Check the test step for failures and skips, then read the per-file table in the run summary.

To repeat the checks locally, activate the virtual environment used above and run these commands from the repository root.

```bash
python -m coverage run -m pytest -q -rs
python -m coverage report -m
python -m coverage html
```

Open htmlcov/index.html to see missed lines highlighted. The first command collects data during the tests. The second reports application line coverage and fails below 95%. The optional third command builds a local report. Coverage counts executed statements. A line can run without every possible input or outcome being tested.

The configuration in pyproject.toml excludes test files and virtual environments. With Member 2's folder absent, the two router registration statements in main.py remain uncovered. After integration, the three summary tests should run automatically. Investigate unexpected skips or missing lines before lowering the threshold.

## How validation works

1. FastAPI validates the expense ID before calling a route. A malformed ID or one outside SQLite's positive signed integer range returns 422. A valid ID without a matching row returns 404.
2. For POST and PUT, ExpenseCreate trims text and checks the body. A title and category each need 1–100 characters. Categories are free text. The optional description allows up to 500 characters. Extra fields such as a client-supplied ID are rejected.
3. Amounts must be positive, with at most ten whole digits and two fractional digits. Decimal validates the input. The existing Float column and numeric responses are unchanged, so the summary tests allow a small rounding tolerance.
4. Use YYYY-MM-DD through the server's current date. A rejected edit must leave the original row and totals unchanged.
5. ExpenseResponse reads the saved SQLAlchemy row. Keeping it separate lets clients still read older rows that predate the new input rules.

## Manual integration exercise

Start the application with `python -m uvicorn main:app --reload` in an activated environment, using a disposable database. Open /docs. Record the actual response after each step. Use today's date and keep the returned IDs. Check GET /expenses/ and, when available, GET /summary and GET /summary/categories.

| Action | Expected result | Total (₹) | Food (₹) | Materials (₹) |
| --- | --- | ---: | ---: | ---: |
| Start with an empty list | 200 | 0 | 0 | 0 |
| POST /expenses/ for posters under Materials | 200 and a new ID | 500 | 0 | 500 |
| Add snacks for ₹350 under Food | New ID | 850 | 350 | 500 |
| Add drinks for ₹150 under Food | New ID | 1000 | 500 | 500 |
| PUT /expenses/{expense_id} for snacks with amount -1 | 422 and original amount retained | 1000 | 500 | 500 |
| Replace snacks with ₹300 of Materials using the same ID and all required fields | 200 | 950 | 150 | 800 |
| DELETE /expenses/{expense_id} for drinks | 200, then 404 on a second delete | 800 | 0 | 800 |

For the first POST use ₹500. A missing category in the summary counts as zero in this table. The API returns total_expenses and a separate category_expenses list containing category and total. Assert amounts by category name because row order can vary.

Try changing just one field per POST. A whitespace-only title, 1.234 as the amount, or 2025-02-29 as the date should return 422 with the field location in detail. Check that rejected requests never change the expense count.
