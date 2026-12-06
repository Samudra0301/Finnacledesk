# Module 4 Requirements: Claim Decision in Code

## Goal
Build `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three finance rules, implemented in pure Python with no AI calls. The function must be testable in isolation because rule logic that depends on data can be tested; rule logic that depends on an AI cannot.

## Functional Requirements

### FR1: Meal limit by grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade. Grade 1 allows ₹1500, grade 2 allows ₹2000, grade 3 allows ₹2500. A claim at or under the limit passes; one rupee over sends the claim to manager review.

**Tested by:** `test_exactly_at_the_meal_limit_passes` (₹2500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2501 fails), `test_the_limit_depends_on_the_grade` (₹1800 is over for grade 1, fine for grade 2).

### FR2: 30-day deadline (FIN-003)
The function checks the expense date against today's date. A claim 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, not text strings.

**Tested by:** `test_thirty_days_old_passes` (expense 2026-11-09, today 2026-12-09 passes), `test_thirty_one_days_old_is_refused_by_fin_003` (expense 2026-11-08, today 2026-12-09 is refused).

### FR3: Duplicate detection (FIN-008)
The function refuses a claim if an earlier claim has the same vendor and date. Vendor comparison ignores capitals and extra spaces: "CAFE AROMA" matches "Cafe  Aroma ". The function builds a set of normalized (vendor, date) pairs once from `earlier_claims`, making each lookup fast.

**Tested by:** `test_a_duplicate_is_refused_by_fin_008` (same vendor and date is refused), `test_same_vendor_on_another_day_is_not_a_duplicate` (same vendor, different date passes).

### FR4: Decision logic
The function checks rules in this order: FIN-008 duplicate, FIN-003 deadline, FIN-001 meal limit. A duplicate is refused with decided_by "FIN-008". A claim past the deadline is refused with decided_by "FIN-003". A claim passing all three rules is approved with decided_by "AUTO-001". Anything not clearly fine (over the meal limit, or no meal limit known for the grade) goes to manager_review with decided_by "".

**Tested by:** `test_a_duplicate_wins_over_the_deadline` (FIN-008 takes precedence), `test_no_known_limit_for_the_grade_goes_to_the_manager` (unknown grade goes to manager review).

### FR5: Check details
The function returns a checks list with three items (FIN-001, FIN-003, FIN-008), each with rule_id, name, checked (what was compared, with specific values), and passed (boolean).

**Tested by:** `test_each_check_says_what_was_compared` (each check has a truthy "checked" field).

## Guardrails

**G1: No AI, no files, no database, no clock inside decide_claim**
The function is pure: all data arrives as arguments. This makes it testable with no setup, and it means the rule logic can't be manipulated by prompt injection or by changing external state. The calling code (`claim_decision.py`) handles all external dependencies.

**Enforced by:** Function signature takes all needed data as parameters; implementation uses only those parameters and standard library date arithmetic.

**G2: Anything unclear goes to manager review, never to approval**
If a grade has no meal limit, or if any rule check is ambiguous, the claim goes to a person. The code never guesses or defaults to approval.

**Enforced by:** Meal limit check: if the grade is not in the rules dict, the check fails and decision is manager_review. Only claims passing all three rules are approved.

**G3: Dates compared as dates, not text**
Text comparison would make "2026-11-09" come after "2026-12-09" alphabetically. Date arithmetic ensures correctness.

**Enforced by:** Parse expense_date string to `datetime.date`, subtract from today, compare the difference in days.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module4.py` has 11 tests covering all three rules, boundary cases (exactly at limit, exactly 30 days), precedence (duplicate wins over deadline), and unknown grades.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a claim and checks that it reaches "Approved automatically (AUTO-001)".
- **Code quality:** `uv run check.py` checks formatting, type hints, and documentation.
