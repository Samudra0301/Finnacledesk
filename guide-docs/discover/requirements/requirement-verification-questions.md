# Module 4 Requirements Verification Questions

## Question 1: Date comparison boundary
When checking if a claim is within 30 days, should we:

A) Count only full days (expense on 2026-11-09, today 2026-12-09 = 30 days, passes) **[Recommended]**
B) Include partial days in the count
C) Count business days only
D) Other (please describe)

**Why recommended:** The docstring says "30 days passes, 31 fails" and the test `test_thirty_days_old_passes` confirms that 2026-11-09 to 2026-12-09 (30 days) passes. This means we subtract the two dates and check if the difference is at most 30 days.

[Answer]:


## Question 2: Vendor normalization for duplicates
When comparing vendors for duplicate detection, should we:

A) Convert to uppercase and collapse multiple spaces to one **[Recommended]**
B) Convert to lowercase and collapse spaces
C) Strip leading/trailing spaces only
D) Other (please describe)

**Why recommended:** The docstring says "Vendors match ignoring capitals and extra spaces" and the test shows "CAFE AROMA" matching "Cafe  Aroma ". Uppercase with collapsed spaces is a standard normalization approach.

[Answer]:


## Question 3: Order of rule checking
If a claim fails multiple rules (e.g., both duplicate and over deadline), which decided_by should we return:

A) Check in order: FIN-008 duplicate first, then FIN-003 deadline, then FIN-001 meal limit **[Recommended]**
B) Return the first failed rule in the order FIN-001, FIN-003, FIN-008
C) Return all failed rules
D) Other (please describe)

**Why recommended:** The docstring says "refused with decided_by FIN-008 if a duplicate, else FIN-003 if past the deadline" and the test `test_a_duplicate_wins_over_the_deadline` confirms that FIN-008 takes precedence over FIN-003.

[Answer]:


## Question 4: Meal limit check behavior
When a grade has no meal limit on the rule card, should we:

A) Send to manager_review with decided_by "" **[Recommended]**
B) Refuse the claim
C) Skip the meal limit check
D) Other (please describe)

**Why recommended:** The module prompt says "anything not clearly fine goes to 'manager_review', never to 'approved': for example... a grade with no limit on the rule card." The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]:


## Question 5: Check structure content
For the "checked" field in each check, should we:

A) Show the specific values compared (e.g., "₹2600 against limit ₹2500 for grade 3") **[Recommended]**
B) Show only the rule name
C) Show a boolean result
D) Other (please describe)

**Why recommended:** The test `test_each_check_says_what_was_compared` requires that check["checked"] is truthy and meaningful. Looking at `claim_decision.py`, the checks there show specific values like "category read from the receipt: meal".

[Answer]:


## Assumptions

1. **Date parsing:** The expense_date arrives as a string in YYYY-MM-DD format and needs to be parsed to datetime.date for comparison with the today parameter.

2. **Vendor normalization:** Building the duplicate set once at the start of the function makes each lookup O(1), which is efficient even with thousands of earlier claims.

3. **Check order in result:** All three checks (FIN-001, FIN-003, FIN-008) appear in the checks list in that order, regardless of which one causes a refusal or manager review.

4. **Amount precision:** The amount is treated as a float for comparison with the meal limit.

5. **Empty earlier_claims:** If earlier_claims is empty, no duplicate can exist, so FIN-008 always passes.
