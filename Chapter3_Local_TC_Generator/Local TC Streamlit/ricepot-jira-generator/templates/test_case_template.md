# Test Case Output Template

Generate each test case using the exact structure below. Repeat the block
for every test case produced. Do not add fields that are not listed here,
and do not remove fields — if a field has no supported value, write
"Not specified in the source requirement."

---

**Test Case ID:** TC-<sequential number, e.g. 001>

**Title:** <short, descriptive title of what is being tested>

**RICE-POT Dimension:** <one of: Regression, Interface, Compatibility,
Error Handling, Positive, Overall/End-to-End, Two-way/Negative>

**Related Jira Issue:** <issue key>

**Preconditions:**
- <precondition 1, only if supported by the requirement/context>

**Test Steps:**
1. <step 1>
2. <step 2>
3. <...>

**Test Data:**
- <only if explicitly supplied or stated in the requirement — otherwise
  "Not specified in the source requirement.">

**Expected Result:**
<what should happen, grounded only in the requirement/acceptance
criteria>

**Environment:**
<only if supplied by the user — otherwise "Not specified in the source
requirement.">

---

## Notes for the generator

- Number test cases sequentially starting at TC-001 for each generation
  run.
- Group test cases by RICE-POT dimension in the final output, using a
  heading per dimension (e.g. `## Positive Testing`) followed by the
  test cases for that dimension.
- Skip any RICE-POT dimension for which no test case can be produced
  without fabricating information.
- End the output with a short "Coverage Notes" section listing any
  information that was missing from the source requirement and
  therefore excluded (e.g. "Acceptance Criteria: Not provided — test
  cases based on summary/description only.").
