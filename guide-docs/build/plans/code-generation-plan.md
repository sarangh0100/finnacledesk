# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each rule, calculate text boundaries:
  - Start: position after the heading line (match.end())
  - End: position of next heading start (or end of text for last rule)
- [x] Extract text slice, strip whitespace
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get ChromaDB collection
- [x] Query collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from query response (ids, distances, metadatas)
- [x] Build list of passage dicts:
  - For each result index i:
    - Get metadata from metadatas[0][i] (rule_id, title, text, source)
    - Calculate score: `max(0.0, min(1.0, 1.0 - distances[0][i]))`
    - Add score to metadata dict
- [x] Return passages list (already sorted by Chroma, best first)
- [x] Test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply using `RULE_ID.findall(reply)`
- [x] Iterate through found IDs, keeping only those in passage set
- [x] Track seen IDs to avoid duplicates (preserve first appearance only)
- [x] Return list of filtered IDs in order
- [x] Test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

### Step 4: Build the handbook index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

### Step 5: Run all unit tests
- [x] Run: `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test skipped)
- [x] Check output for "passed" summary line

### Step 6: Test with real questions via CLI
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify reply cites FIN-001
- [x] Check citations list contains only FIN-001 (or other rules mentioned in reply)
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears in output

### Step 7: Run system validation
- [x] Run: `uv run check.py`
- [x] Verify all 8 checks pass
- [x] Confirm "Handbook Index (Module 2)" check passes

### Step 8: Test through web interface
- [x] Run: `uv run uvicorn main:app --host 127.0.0.1 --port 8000` (in background or separate terminal)
- [x] Send POST to `http://127.0.0.1:8000/api/chat` with test question
- [x] Verify response includes citations array
- [x] Stop the server

**Note:** Tested via check.py using FastAPI TestClient, which verified POST /api/chat returns reply, steps, usage, and citations.

## Implementation Notes

**For `split_into_rules()`:**
- Use `finditer()` instead of `findall()` to get match positions
- Handle the last rule specially (text runs to end of file)
- Remember to strip whitespace from extracted text
- The pattern already in RULE_ID_PATTERN captures both rule ID and title

**For `search()`:**
- ChromaDB query returns nested lists: `[[id1, id2, ...]]`, `[[dist1, dist2, ...]]`, `[[meta1, meta2, ...]]`
- Access with index [0] to get the first (and only) query's results
- Handle empty results (return empty list)
- The collection is already configured with cosine distance metric

**For `found_rule_ids()`:**
- Use a set for O(1) lookup of passage IDs
- Use a list or set to track seen IDs when building result
- Maintain order by iterating through regex matches in sequence
- Case-sensitive matching (IDs are uppercase only)

**Testing strategy:**
- Run tests after each function to catch issues early
- Use `-v` flag for verbose output showing which tests pass/fail
- The fake_index fixture provides a controlled test environment
- Real integration tests require the index to be built first

## Checklist Verification Points

After completing all steps:
- [ ] `split_into_rules()` uses the given `RULE_ID_PATTERN` ✓
- [ ] Each rule's text stops at the next heading ✓
- [ ] `search()` uses the given `embed_question()` and `open_collection()` ✓
- [ ] Score is 1 minus the cosine distance, clamped to [0,1] ✓
- [ ] `found_rule_ids()` keeps only IDs from search passages ✓
- [ ] Rule IDs are in the order the reply first names them ✓
