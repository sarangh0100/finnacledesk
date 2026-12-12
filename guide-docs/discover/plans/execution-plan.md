# Execution Plan - Module 2: RAG over Finance Handbook

## Overview

This module implements three functions to enable retrieval-augmented generation over the Finance handbook. No new files are created; only two existing files are modified to fill in the placeholder functions.

## Files to Modify

### 1. `build_index.py` - Handbook parsing
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**Changes:**
- Parse the cleaned markdown text using the given `RULE_ID_PATTERN` regex
- Extract rule ID and title from each `### **FIN-001 Title**` heading
- Capture text from end of heading to start of next heading (or EOF)
- Build dict with `rule_id`, `title`, `text`, and `full_content` for each rule

**Why here:** This function is called by `build_index.py` during the embedding process. It transforms raw markdown into structured passages that get stored in ChromaDB.

### 2. `handbook_search.py` - Search and filtering
**Functions to implement:**
- `search(question: str) -> List[dict]`
- `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Changes for `search()`:**
- Call `embed_question()` to convert the question to a vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection for TOP_K nearest neighbors
- Calculate score as `max(0, min(1, 1 - distance))` for each result
- Return list of passage dicts with metadata fields plus score

**Changes for `found_rule_ids()`:**
- Use `RULE_ID` regex to find all rule IDs mentioned in the reply
- Build set of rule IDs that appear in passages (from `passage["rule_id"]`)
- Filter reply IDs to keep only those in the passages set
- Return list preserving first-appearance order, no duplicates

**Why here:** `handbook_search.py` is the shared module for both the desk and (in Module 3) the MCP server. These functions are traced at a higher level by `handler.py`.

## Files That Will NOT Change

The following are given and working:
- `build_index.py`: download, clean_markdown, embed_passages, build_index, main
- `handbook_search.py`: open_collection, embed_question (helper functions)
- `handler.py`: All of it (calls our search functions)
- `main.py`: FastAPI routes
- `ui/`: Frontend code
- `tests/test_module2.py`: Locked test file
- `pyproject.toml`: Dependencies (chromadb pinned at 1.5.9)
- `.env`: API keys

## Implementation Order

1. **Implement `split_into_rules()` first**
   - Start with the parsing logic since it's self-contained
   - Test immediately with: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
   - Verify boundaries with: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

2. **Implement `search()` second**
   - Requires the index to be built first with `uv run build_index.py`
   - Test with: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first`
   - Verify scoring with: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

3. **Implement `found_rule_ids()` third**
   - Pure Python function, no dependencies on index
   - Test with: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept`
   - Integration test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

4. **Run full integration tests**
   - Build real index: `uv run build_index.py` (should show "Rules indexed: 12")
   - Test meal question: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
   - Test hallucination prevention: `uv run ask.py "What does rule FIN-099 say?" --as E012` (no FIN-099 in citations)
   - Full system check: `uv run check.py` (all 8 checks must pass)

## What We Will NOT Do

- Not adding new command-line arguments or configuration options
- Not creating additional test files (unless we want extra tests for our own verification)
- Not modifying the embedding model or ChromaDB settings
- Not changing the UI or API endpoints
- Not implementing conversation history (that's Module 3)
- Not adding logging beyond what's already in the given code
- Not creating documentation files (keeping code self-documenting through docstrings)

## Testing Strategy

**Unit tests (isolated):**
- Use the fake embedder and throwaway Chroma collection from test fixtures
- No API key required
- Fast feedback on parsing and filtering logic

**Integration tests (with real API):**
- Build the actual index with Gemini embeddings
- Query with real questions
- Verify end-to-end behavior through CLI

**Validation:**
- All tests in `tests/test_module2.py` must pass (live test skipped without RUN_LIVE=1)
- `check.py` validates entire system including handbook index existence
- Manual verification of citations for edge cases (hallucinated rule IDs)
