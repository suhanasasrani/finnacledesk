# Code Generation Plan - Module 3a

## Steps

### Step 1: Create the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Inherit from `BaseModel`
- [x] Add docstring: "The checked input of get_my_expense_claims."
- [x] Add `pass` statement (no fields)

**Why:** Pydantic validates the tool's arguments. An empty model means the tool accepts no inputs, so the AI model cannot specify an employee ID. The test `test_the_tool_takes_no_inputs()` checks this.

### Step 2: Create helper function to read and filter claims
- [x] Add function `_get_claims_for_employee(employee_id: str) -> list[dict]` before the tool
- [x] Open `data/expense_claims.csv` using `csv.DictReader`
- [x] Filter rows where `employee_id` matches the parameter
- [x] Sort filtered claims by `submitted_on` date, newest first (use `sorted()` with `reverse=True`)
- [x] Return the sorted list of claim dictionaries

**Why:** This separates the CSV reading logic from the tool function, making the code clearer. The function returns plain Python dicts that will be converted to JSON. Sorting here ensures FR4 (newest first) is met.

### Step 3: Create the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model that includes:
  - What the tool does (returns the employee's own expense claims)
  - That it takes no input
  - What it returns: JSON list of claims
  - The fields in each claim and their formats (dates YYYY-MM-DD, amounts in rupees)
- [x] Read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If `asker_id is None`, raise `ValueError("No asker identified in the request")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call helper function: `claims = _get_claims_for_employee(asker_id)`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** The docstring is what the AI model reads, so it must be complete and clear. Reading asker_id with `getattr` follows the pattern from `search_handbook`. The ValueError ensures G2 (fail securely when identity is missing). Using the logger writes to stderr, not stdout, satisfying G3.

### Step 4: Run the locked tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Verify all tests pass

### Step 5: Run manual tool checks
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows EXP-0031 and EXP-0027 in that order

### Step 6: Run full desk validation
- [x] Run `uv run check.py`
- [x] Verify all checks pass

## Implementation Notes

**Imports needed:** Already present in `server.py`:
- `csv` module (add to imports)
- `json` (already imported)
- `logging` (already imported)
- `typing` for type hints (already imported)
- `Context` from `mcp.server.fastmcp` (already imported)
- `BaseModel` from `pydantic` (already imported)

**CSV file path:** Use `data/expense_claims.csv` as a relative path from the project root. The MCP server's cwd is set to PROJECT_FOLDER by `mcp_runtime.py`.

**Date sorting:** The `submitted_on` field is in YYYY-MM-DD format, which sorts correctly as strings, so no date parsing is needed.
