# Expense API test plan

These are proposed checks. Run them in Swagger UI at /docs against an empty test database. Use the routes and request fields shown there. Record the actual status and response for each step. Run the summary checks once the summary routes are integrated.

## Follow one expense through the API

Use today's date for each entry. Keep the IDs returned by POST /expenses so the checks work even when IDs do not start at 1.

| Action | Expected result | Total (₹) | Food (₹) | Materials (₹) |
| --- | --- | ---: | ---: | ---: |
| GET /expenses before starting | Empty list | 0 | 0 | 0 |
| Add posters for ₹500 under Materials | New ID | 500 | 0 | 500 |
| Add snacks for ₹350 under Food | New ID | 850 | 350 | 500 |
| Add drinks for ₹150 under Food | New ID | 1000 | 500 | 500 |
| PUT /expenses/{id} for snacks with amount −1 | Reject and keep ₹350 | 1000 | 500 | 500 |
| Replace snacks with ₹300 of Materials using the same ID | GET by ID shows the new category and amount | 950 | 150 | 800 |
| DELETE /expenses/{id} for drinks | GET by that ID returns 404 | 800 | 0 | 800 |

After each action, compare GET /summary and GET /summary/categories with the table. An absent category counts as zero here. Check that the category totals add up to the overall total. Repeat the deletion and expect 404 with no change in spending.

## Validation checks

Start with a valid expense. Change one field per request so the cause of each error is clear.

- Omit the title, then try a title containing only spaces.
- Try amounts of 0, -1 and 1.234. Check that 0.01 succeeds separately.
- Try an impossible date such as 2025-02-29.
- GET an expense with a nonnumeric ID, then use a well-formed ID known to be absent. Expect 422 for malformed input and 404 for a missing record.

For each rejected POST, check that the error identifies the field and that the list and total stay unchanged. Agree on category names, date restrictions and rounding rules before automating those checks.
