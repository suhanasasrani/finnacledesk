# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add new tool function

**What will be added:**
- An empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- A helper function to read and filter claims from `data/expense_claims.csv`
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Reads the asker_id from the request context meta
  - Raises an error if asker_id is missing
  - Reads and filters the CSV for the asker's claims
  - Sorts claims by submitted_on date, newest first
  - Returns the claims as JSON

**Location:** After the existing `search_handbook` tool, following the comment "# Module 3a: add the get_my_expense_claims tool below this line."

## Tests to Run

### 1. Module 3a locked tests
**Command:** `uv run pytest tests/test_module3a.py`

**Purpose:** Verify all functional requirements:
- Tool exists in the MCP server
- Tool has no inputs
- Returns only the asker's claims
- Sorts newest first
- Has all required fields
- Refuses calls without asker_id
- Returns empty list for unknown employees

### 2. Manual tool check for E017
**Command:** `uv run tools_check.py --as E017`

**Expected:** One claim (EXP-0033) for employee E017 only

### 3. Manual tool check for E012
**Command:** `uv run tools_check.py --as E012`

**Expected:** Two claims (EXP-0031, EXP-0027) for employee E012 only, newest first

### 4. Full desk validation
**Command:** `uv run check.py`

**Purpose:** Confirm the MCP server still works with the existing desk setup

## What Will Not Be Done

- No changes to `mcp_runtime.py` (already handles passing asker_id in meta)
- No changes to `handler.py` (Module 3b will add the agent that calls this tool)
- No changes to the locked test file `tests/test_module3a.py`
- No changes to data files `data/expense_claims.csv` or `data/employees.csv`
- No caching of CSV data (file is read fresh each time)
- No pagination or filtering by status/date (out of scope)
- No new endpoints in `main.py` (the tool is called through MCP only)

## Implementation Order

1. Create the empty Pydantic input model
2. Create a helper function to read claims from CSV and filter by employee_id
3. Create the `get_my_expense_claims` tool function with proper error handling and sorting
4. Run all tests and verify success criteria
