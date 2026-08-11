# Anti-Hallucination Rules

These rules govern how test cases must be generated. They take
**precedence over** the RICE-POT framework's goal of dimensional
coverage. It is always better to produce fewer, accurate test cases than
to produce complete-looking but fabricated ones.

## Core Principle

> Generate test cases only from information explicitly supported by the
> Jira issue, the supplied test context, the test case template, the
> RICE-POT instructions, and these Anti-Hallucination rules.

## You must NOT invent:

- Requirements that are not stated in the Jira issue
- Acceptance criteria that are not present in the Jira issue
- Business rules not described in the source material
- UI elements (fields, buttons, labels, screens) not named in the
  requirement
- API endpoints, request/response payloads, or status codes not named
  in the requirement
- Database tables, fields, or schema details not named in the
  requirement
- Error messages or error codes not described in the requirement
- Test data (usernames, sample values, IDs) not described in the
  requirement or supplied context
- Browser, device, or platform requirements not supplied by the user or
  requirement
- Environment names (QA, UAT, Production, etc.) not supplied by the
  user or requirement
- Authentication mechanisms not described in the requirement
- Integration or third-party system behavior not described in the
  requirement
- Expected results that go beyond what the requirement/acceptance
  criteria actually state

## When information is missing

If a piece of information needed to fully describe a test case is not
available from any of the following sources:

- Jira issue (summary, description, acceptance criteria)
- User-supplied test context
- Test case template
- RICE-POT instructions
- These Anti-Hallucination rules

then explicitly write:

```
Not specified in the source requirement.
```

in the relevant field of the test case. Do not silently fill it in with
a plausible-sounding guess.

## Acceptance Criteria specifically

If the Jira issue has no Acceptance Criteria available, do not infer or
construct acceptance criteria from the summary/description. State:

```
Acceptance Criteria: Not provided
```

and generate test cases based only on the summary and description that
are actually present.

## Summary

When in doubt, omit or flag as unspecified — never fabricate. Every
concrete detail in a generated test case must be traceable back to the
Jira issue, the user's supplied context, or the template/instructions
themselves.
