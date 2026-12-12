# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook, each rule's text runs from the end of its heading to the start of the next heading. The handbook has rules like FIN-001, FIN-003, then AUTO-001 at the end. Should AUTO-001's text run to the end of the file, or stop at the "How to claim" section (which has no rule ID)?

**Options:**
- A) AUTO-001 text runs to the end of the file (includes "How to claim" section)
- B) AUTO-001 text stops before "How to claim" (only content between its heading and next ## heading)
- C) Parse "How to claim" as a separate rule even though it has no ID
- D) Other (please describe)

**Recommended:** A - The pattern matches ### headings with rule IDs. AUTO-001's text should include everything after it until the file ends or another ### heading with a rule ID appears.

[Answer]: A - The pattern matches ### headings with rule IDs. AUTO-001's text should include everything after it until the file ends or another ### heading with a rule ID appears.

## Question 2: Score calculation edge cases
The score is "1 minus the cosine distance, kept between 0 and 1". Should we clamp negative values to 0, or can we assume Chroma never returns distances outside [0, 2]?

**Options:**
- A) Clamp: `max(0, min(1, 1 - distance))` to handle any edge case
- B) Simple subtraction: `1 - distance` assuming Chroma gives valid ranges
- C) Raise an error if distance is outside [0, 2]
- D) Other (please describe)

**Recommended:** A - Defensive programming. Clamping ensures the score stays in [0, 1] even if Chroma's behavior changes.

[Answer]: A - Defensive programming. Clamping ensures the score stays in [0, 1] even if Chroma's behavior changes.

## Question 3: Rule ID extraction order
When extracting rule IDs from Gemini's reply, if the reply says "See FIN-001 for meals. For deadlines, check FIN-003. Also FIN-001 covers breakfast.", should the returned list be:

**Options:**
- A) ["FIN-001", "FIN-003"] - each ID once, in order of first appearance
- B) ["FIN-001", "FIN-003", "FIN-001"] - all occurrences, preserving duplicates
- C) ["FIN-001", "FIN-003"] sorted alphabetically
- D) Other (please describe)

**Recommended:** A - The docstring says "in the order the reply first names them", which means first appearance only, no duplicates.

[Answer]: A - The docstring says "in the order the reply first names them", which means first appearance only, no duplicates.

## Question 4: Empty or no results handling
If the handbook search finds no passages (empty collection or query fails), or if the reply mentions no rule IDs at all, what should the functions return?

**Options:**
- A) `search()` returns empty list `[]`, `found_rule_ids()` returns empty list `[]`
- B) `search()` raises an exception, `found_rule_ids()` returns `[]`
- C) Both return None
- D) Other (please describe)

**Recommended:** A - Return empty lists. The handler already checks for empty passages and handles it gracefully.

[Answer]: D Other: Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

## Question 5: Case sensitivity in rule ID matching
Should `found_rule_ids()` match rule IDs case-insensitively (so "fin-001" in the reply matches "FIN-001" from search), or exact case only?

**Options:**
- A) Case-insensitive matching (FIN-001, fin-001, Fin-001 all match)
- B) Exact case only (must be FIN-001)
- C) Normalize to uppercase before matching
- D) Other (please describe)

**Recommended:** B - The RULE_ID pattern is `[A-Z]+-\d{3}` (uppercase only), and Gemini is instructed to use uppercase. Keep it simple with exact matching.

[Answer]: B - The RULE_ID pattern is [A-Z]+-\d{3} (uppercase only), and Gemini is instructed to use uppercase. Keep it simple with exact matching.

## Assumptions

1. **The saved handbook in `handbook/finance-policy.md` is authoritative** - We'll use it as the test source, and it matches the format the tests expect (12 rules with the pattern `### **RULE-ID Title**`).

2. **Chroma's `query()` returns results sorted by distance** - We'll use the order Chroma returns and add scores to each passage.

3. **TOP_K is sufficient** - The constant `TOP_K = 5` in handbook_search.py is the right number of passages to retrieve. We won't make it configurable.

4. **The rule ID regex in RULE_ID catches all IDs in replies** - The pattern `\b[A-Z]+-\d{3}\b` will match all valid rule IDs (FIN-001, AUTO-001, etc.) when scanning Gemini's reply text.

5. **All three functions are synchronous** - No async/await needed; the functions are called synchronously from `handler.py` and tests.

6. **Metadata fields are sufficient** - Chroma stores rule_id, title, text, and source in metadata. We don't need additional fields like section numbers or rule categories.
