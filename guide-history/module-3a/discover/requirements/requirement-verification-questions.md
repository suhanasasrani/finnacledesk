# Requirements Verification Questions - Module 3a

## Question 1: Error message wording
When the tool is called without an asker_id in the meta, what should the error message say?

**Options:**
A. "Missing asker_id in request context"
B. "No asker identified in the request"
C. "Authentication required"
D. Other (please describe)

**Recommended:** B - Clear and simple for the model and developers to understand.

[Answer]: B


## Question 2: Return format for unknown employee
If the asker_id is in the request but the employee does not exist in the data (like E999 in the test), what should the tool return?

**Options:**
A. Empty list `[]`
B. Error message
C. Null value
D. Other (please describe)

**Recommended:** A - The test expects an empty list, and it makes sense: a valid employee with no claims would also get an empty list.

[Answer]: A


## Question 3: Date sorting order
The requirement says "newest first". Should this be sorted by expense_date or submitted_on?

**Options:**
A. Sort by expense_date (when the expense happened)
B. Sort by submitted_on (when the claim was filed)
C. Sort by claim_id (which seems to increase with submission time)
D. Other (please describe)

**Recommended:** B - "Newest" in a claims context usually means most recently submitted, and that's what employees care about when checking claim status.

[Answer]: B


## Question 4: CSV parsing approach
How should we read the expense_claims.csv file?

**Options:**
A. Use Python's csv.DictReader from the standard library
B. Use pandas
C. Read the file and parse manually
D. Other (please describe)

**Recommended:** A - Standard library DictReader is simple, has no extra dependencies, and matches the scale of this data.

[Answer]: A


## Question 5: Field type conversions
Should the tool convert any field types (for example, amount to float)?

**Options:**
A. Return all fields as strings, exactly as they appear in the CSV
B. Convert amount to float (number), keep others as strings
C. Convert dates to date objects
D. Other (please describe)

**Recommended:** A - The description says "amounts in rupees" but doesn't specify numeric type. JSON supports numbers, but keeping strings is simpler and matches how the handbook tool returns data. The model can read either.

[Answer]: A


## Assumptions

If you don't answer these questions, I'll proceed with these assumptions:

1. Error message for missing asker will say "No asker identified in the request".
2. Unknown employees get an empty list `[]`.
3. Claims are sorted newest first by `submitted_on` date.
4. I'll use csv.DictReader to parse the file.
5. All fields returned as strings, as they appear in the CSV.
6. The tool will read the CSV file fresh on each call (no caching), since the server is fast and claims might change.
