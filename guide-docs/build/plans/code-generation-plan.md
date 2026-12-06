# Module 4 Code Generation Plan

## Implementation Steps

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object for date arithmetic

- [x] **Step 2:** Build a set of normalized (vendor, date) pairs from earlier_claims for duplicate detection
  - Normalize each vendor: strip whitespace, convert to uppercase, collapse multiple spaces to one
  - Create a set of tuples: (normalized_vendor, expense_date)

- [x] **Step 3:** Check FIN-008 duplicate rule
  - Normalize the claim's vendor the same way
  - Check if (normalized_vendor, expense_date) is in the set
  - Record the check with what was compared and whether it passed
  - If duplicate found: return refused with decided_by "FIN-008"

- [x] **Step 4:** Check FIN-003 deadline rule
  - Calculate days old: (today - expense_date).days
  - Check if days old <= max_age_days (30)
  - Record the check with what was compared and whether it passed
  - If over deadline: return refused with decided_by "FIN-003"

- [x] **Step 5:** Check FIN-001 meal limit rule
  - Look up the grade in rules["meal_limit"]
  - If grade not found: check fails (no limit known)
  - If grade found: check if amount <= limit
  - Record the check with what was compared and whether it passed

- [x] **Step 6:** Decide the final decision
  - If all three checks passed: return approved with decided_by "AUTO-001"
  - If FIN-001 failed (over limit or no limit): return manager_review with decided_by ""
  - Return the result dict with decision, decided_by, and the three checks

## Why This Order

1. **Parse date first** because both the duplicate check and deadline check need it.
2. **Build duplicate set once** at the start, so all comparisons are O(1) lookups.
3. **Check in rule precedence order** (FIN-008, FIN-003, FIN-001) so duplicates and late claims return early with the correct decided_by.
4. **Record all three checks** even if one causes early return, because the calling code and tests expect all three in the checks list.
