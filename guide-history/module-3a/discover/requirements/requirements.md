# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure tool to FinnacleDesk's MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool declaration and interface
The MCP server must expose a tool named `get_my_expense_claims` that accepts zero inputs. The Pydantic model that validates the tool's inputs must have no fields, so the AI model has no way to specify an employee ID in the arguments.

**Test:** The test `test_the_tool_takes_no_inputs()` confirms the tool's input schema has no properties.

### FR2: Identity from system context
The tool must read the asker's employee ID from the request context meta (`ctx.request_context.meta.asker_id`), never from tool arguments. If the meta has no asker_id, the tool must raise an error with the message "No asker identified in the request".

**Test:** The test `test_a_call_with_no_asker_is_refused()` calls the tool without meta and confirms it returns an error mentioning "asker".

### FR3: Return only the asker's claims
The tool must read `data/expense_claims.csv` and return only the claims where `employee_id` matches the asker. Each claim is returned as a JSON object with these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. All fields are strings, exactly as they appear in the CSV. If the employee has no claims, or the employee ID is not in the data, return an empty list.

**Test:** The test `test_an_employee_sees_only_their_own_claims()` confirms E017 sees only EXP-0033. The test `test_an_unknown_employee_gets_no_claims()` confirms E999 gets an empty list.

### FR4: Sort newest first
Claims must be sorted by `submitted_on` date, newest first. For example, if E012 has claims submitted on 2026-12-02 (EXP-0031) and 2026-11-21 (EXP-0027), the tool returns [EXP-0031, EXP-0027].

**Test:** The test `test_claims_come_newest_first()` confirms E012's claims are ordered [EXP-0031, EXP-0027].

### FR5: Field format and completeness
Each returned claim must include all eight fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Dates are in YYYY-MM-DD format, amounts are strings representing rupees.

**Test:** The test `test_each_claim_has_the_described_fields()` checks that E017's claim has all eight fields and that expense_date is "2026-12-07".

### FR6: Clear tool description for the AI model
The tool's docstring must tell the model what the tool returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and that the tool takes no input. This description is what the model reads when deciding whether to call the tool.

**Test:** Manual review of the docstring confirms it describes the return format and states the tool takes no input.

## Guardrails

**G1: No cross-employee data access**
The tool must never return one employee's claims to another employee. The employee ID comes from the system (the request meta), not from the AI model's arguments. This design makes it impossible for the model to request another employee's data, even if prompted to do so.

**Enforcement:** The tool has zero inputs (FR1), so the model cannot specify an employee. The asker is read from `ctx.request_context.meta.asker_id` (FR2), which the desk's runtime sets and the model cannot see or change.

**G2: Fail securely when identity is missing**
If the tool is called without an asker_id in the meta, it must refuse the request with a clear error. It must never return all claims or guess an identity.

**Enforcement:** The tool checks `asker_id` immediately (FR2). If it is None, the tool raises an error before reading the CSV.

**G3: No logging to stdout**
The MCP server communicates with the desk over stdout using JSON-RPC. Any print to stdout breaks the protocol. All logging must go to stderr.

**Enforcement:** Use Python's `logging` module with `logger.info()`, which writes to stderr by default. Never use `print()` in the tool.

## Out of Scope
- Filtering claims by status or date (the model can filter the returned list if needed)
- Pagination or limits (the data set is small)
- Caching the CSV data (the file is read fresh on each call, so changes are seen immediately)
