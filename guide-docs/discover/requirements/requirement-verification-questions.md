# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, what should each rule's `text` field contain?

**Options:**
A. Everything from the rule heading to the end of the handbook  
B. Only the first paragraph after the heading  
C. Everything from after the heading line to just before the next heading (or end of file)  
D. The full content including the heading  
E. Other (please describe)

**Recommended:** C  
**Reason:** The prompt states "A rule's text runs from the end of its heading to the start of the next heading" to prevent one rule from swallowing another.

[Answer]:C

---

## Question 2: Score calculation
The search returns passages with a score from 0 to 1. How should this score be calculated from Chroma's cosine distance?

**Options:**
A. Use the cosine distance directly  
B. 1 minus the cosine distance, clamped between 0 and 1  
C. The cosine similarity (which Chroma doesn't provide directly)  
D. Normalize the distances across all results  
E. Other (please describe)

**Recommended:** B  
**Reason:** The prompt explicitly states "the score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Cosine distance of 0 means identical vectors (score 1), distance of 2 means opposite (score 0).

[Answer]:B

---

## Question 3: Citation filtering logic
When a reply mentions rule IDs, which ones should appear as citations?

**Options:**
A. All rule IDs that appear in the reply  
B. Only rule IDs that exist in the handbook  
C. Only rule IDs that were in the passages the search returned  
D. Only rule IDs that have a score above 0.7  
E. Other (please describe)

**Recommended:** C  
**Reason:** The prompt states "shows as sources only the rules that the search really found" and "An ID the search didn't find is never returned" so FIN-099 (made-up) won't appear even if Gemini mentions it.

[Answer]:C

---

## Question 4: Order of citations
When multiple valid rule IDs are found in the reply, in what order should they be returned?

**Options:**
A. Alphabetically by rule ID  
B. By their score from the search (highest first)  
C. In the order the reply first mentions them  
D. In the order they appear in the handbook  
E. Other (please describe)

**Recommended:** C  
**Reason:** The prompt states for `found_rule_ids()`: "in the order the reply first names them." This preserves the reply's narrative flow.

[Answer]:C

---

## Question 5: Handling edge cases in rule splitting
What should happen if the handbook has text before the first rule heading?

**Options:**
A. Ignore it - only return rules that match RULE_ID_PATTERN  
B. Create a special rule with ID "INTRO" for the preamble  
C. Include it in the first rule's text  
D. Raise an error  
E. Other (please describe)

**Recommended:** A  
**Reason:** The function should return one passage per rule, and rules are identified by RULE_ID_PATTERN matches. The handbook has a preamble, but the tests expect exactly 12 rules, which matches the 12 rule headings.

[Answer]:A

---

## Question 6: Empty search results
What should `found_rule_ids()` return if the reply mentions no rule IDs, or mentions only rule IDs that weren't in the passages?

**Options:**
A. Return all passage rule IDs (since they were found)  
B. Return an empty list  
C. Return None  
D. Raise an exception  
E. Other (please describe)

**Recommended:** B  
**Reason:** The function should return "the rule IDs the reply mentions that the search found." If the reply mentions none, or only made-up ones, the intersection is empty.

[Answer]:6

---

## Assumptions

1. **RULE_ID_PATTERN is correct:** The given pattern `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` correctly identifies rule headings in the cleaned handbook.

2. **One rule per heading:** Each heading that matches the pattern starts exactly one rule; there are no nested or grouped rules.

3. **Chroma query returns distances:** When we call `collection.query()`, the result includes `distances` which are cosine distances.

4. **TOP_K constant is sufficient:** The given `TOP_K = 5` is appropriate for retrieving relevant context without overwhelming Gemini.

5. **Case-sensitive rule IDs:** Rule IDs are always uppercase letters, hyphen, three digits (e.g., FIN-001), and matching them in the reply is case-sensitive.

6. **No duplicate rule IDs:** Each rule ID appears only once in the handbook.
