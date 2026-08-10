# QA Anti-Hallucination Analysis — VWO Login Dashboard (app.vwo.com)

**Source documents used:** Req.docx (PRD: "Product Requirements Document: VWO Login Dashboard"), File.md (Anti-Hallucination QA Rules)
**Scope note:** No information outside the PRD text was used. Where the PRD itself cites external articles (e.g., IEEE, LearnUI, Medium) as inspiration/best-practice references rather than app.vwo.com specifications, those items are treated as **directional intent, not confirmed system behavior**, per the anti-hallucination rule "DO NOT assume default or typical system behavior."

---

## Step 1: Verified Facts (traceable to PRD text)

| # | Verified Fact | PRD Section |
|---|---|---|
| 1 | Login requires an email address field and a password field. | Existing Features |
| 2 | A "Remember Me" checkbox exists for persistent login sessions. | Existing Features |
| 3 | An account registration / free trial link exists on the login page. | Existing Features |
| 4 | A banner announces a new UI with Light and Dark Mode options. | Existing Features |
| 5 | Authentication is primarily email + password based. | Authentication System |
| 6 | 2FA (Multi-Factor Authentication) is described as "optional." | Authentication System |
| 7 | SSO (Single Sign-On) is intended for enterprise/organizational accounts. | Authentication System |
| 8 | Field validation is expected to occur "on blur" (real-time). | User Input Validation |
| 9 | Email format is automatically validated. | User Input Validation |
| 10 | Password strength indicators are expected to give visual feedback. | User Input Validation |
| 11 | Error messages for failed authentication should be "clear and actionable." | User Input Validation |
| 12 | A forgot-password flow with secure token generation is required. | Password Management |
| 13 | Password complexity standards are required, but no specific rule is stated. | Password Management |
| 14 | Login page load time target is stated as within 2 seconds. | Performance Requirements |
| 15 | High availability target is stated as 99.9% uptime. | Scalability |
| 16 | Target login success rate is stated as 95%+. | Success Metrics |
| 17 | Social login integration (Google, Microsoft, etc.) is listed as optional. | Third-Party Services |
| 18 | Theme support (Light/Dark Mode) is tied to current announcements. | Branding and Visual Design |

---

## Step 2: Missing / Unknown Information — Table (Facts the AI/QA team needs before writing deterministic test cases)

| # | Missing Fact | Why It Blocks Test-Case Creation | Area Affected |
|---|---|---|---|
| 1 | Exact password complexity rules (min/max length, required character types, disallowed patterns) | Cannot write pass/fail assertions for password field validation without a defined rule | Password Management |
| 2 | Exact error message text and error codes shown on invalid login (wrong email, wrong password, locked account, etc.) | "Clear, actionable error messages" is not verifiable without literal copy or code values | User Input Validation |
| 3 | Session timeout duration(s) — default and "Remember Me" duration | PRD says "configurable" but gives no value(s) to assert against | Session Management |
| 4 | Rate-limiting / brute-force threshold (number of attempts, lockout duration) | "Protection against brute force attacks" has no numeric threshold to test | Compliance Standards |
| 5 | 2FA method(s) actually supported (SMS, TOTP app, email OTP, hardware key) | "Optional 2FA" does not specify which method(s) exist on app.vwo.com | Authentication System |
| 6 | SSO protocol(s) actually implemented (SAML vs OAuth vs both) and which identity providers | PRD lists both generically; no confirmation of what's live | Third-Party Services |
| 7 | Forgot-password token expiry time and delivery channel confirmation (email only?) | "Secure token generation" has no expiry value or channel confirmation | Password Management |
| 8 | Password reset link/token single-use vs multi-use behavior | Not stated whether a used/expired token is rejected | Password Management |
| 9 | Exact CAPTCHA/bot-protection presence and trigger condition | Not mentioned in PRD at all | Security Specifications |
| 10 | Account lockout notification behavior (is user/admin notified?) | Not stated | Security Specifications |
| 11 | Mobile keyboard type specification (e.g., email keyboard) — exact platforms covered (iOS/Android) | PRD says "specialized mobile keyboards" without platform-specific detail | Interface Design |
| 12 | WCAG conformance testing scope (which specific success criteria are in scope for QA sign-off) | PRD states "WCAG 2.1 AA compliance" generally; no per-criterion checklist given | Accessibility Standards |
| 13 | Definition of "successful login" redirect target URL/state | Not specified beyond "VWO Core Platform" | Platform Integrations |

---

## Step 3: Generated Output — Test Case for the Missing Requirement

Focus requirement: **Password Complexity Validation** (Missing Fact #1 above), since the PRD explicitly acknowledges the requirement exists ("Password Requirements: Enforced security standards for password complexity") but does not define the rule itself. Per the anti-hallucination rules, no complexity rule (e.g., "8 characters, 1 uppercase, 1 number") can be assumed or invented.

### Test Case: TC-PWD-001 — Password Complexity Enforcement at Login/Reset

| Field | Value |
|---|---|
| **Test Case ID** | TC-PWD-001 |
| **Title** | Verify system enforces documented password complexity rules |
| **Preconditions** | User has access to app.vwo.com login/reset password screen. |
| **Test Steps** | 1. Navigate to the password entry field (login or password-reset flow, per PRD "Password Requirements"). 2. Enter a password value. 3. Attempt to submit. |
| **Expected Result** | **Insufficient information to determine.** The PRD confirms that "enforced security standards for password complexity" exist, but does not state the specific rule (minimum length, character classes, disallowed values). No pass/fail assertion can be written until this rule is provided. |
| **Inference (low confidence)** | If a complexity rule is later supplied (e.g., by product/API documentation), this test case should be expanded into explicit boundary sub-cases (below minimum, at minimum, above maximum, missing required character class, common/breached password rejection). |
| **Status** | **Blocked — cannot be executed as a deterministic test case until Missing Fact #1 is resolved.** |

### Supporting placeholder sub-cases (structure only — values intentionally left blank pending Missing Fact #1)

| Test Case ID | Scenario | Input | Expected Result |
|---|---|---|---|
| TC-PWD-001a | Password below minimum length | *Insufficient information to determine* | *Insufficient information to determine* |
| TC-PWD-001b | Password missing a required character type | *Insufficient information to determine* | *Insufficient information to determine* |
| TC-PWD-001c | Password meets minimum stated complexity | *Insufficient information to determine* | *Insufficient information to determine* |
| TC-PWD-001d | Password strength indicator visual state matches input | Per PRD Fact #10 (strength indicator exists) | *Insufficient information to determine* — exact strength thresholds/labels (e.g., "Weak/Medium/Strong") not defined in PRD |

---

## Step 4: Self-Validation Check

- All rows in "Verified Facts" trace directly to a stated PRD line item — no external or assumed detail was added. ✅
- No specific numeric values (length, timeout, thresholds, error codes) were invented anywhere in the test case. ✅
- Every place where a concrete value would normally appear is explicitly marked **"Insufficient information to determine"** rather than filled with a plausible/typical default. ✅
- One conditional statement is labeled **"Inference (low confidence)"** and clearly separated from verified content. ✅
- No contradictions found between Step 1 facts and Step 3 output. ✅
- Output format matches the mandated structure: Verified Facts → Missing/Unknown Information → Generated Output → Self-Validation Check. ✅
