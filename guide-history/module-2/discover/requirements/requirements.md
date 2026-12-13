# Requirements - Module 2: RAG over Finance Handbook

## Goal

Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions using the company handbook instead of Gemini's general knowledge. The system must show only real handbook rules as sources, never made-up rule IDs.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the Finance handbook into individual rule passages, each with its rule ID, title, and text.

**How:** The `split_into_rules()` function in `build_index.py` parses markdown text using the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`). Each rule's text runs from the end of its heading to the start of the next rule heading (or end of file for the last rule).

**Returns:** A list of dicts, each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content (between headings, whitespace trimmed)
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** The handbook splits into exactly 12 rules. FIN-001 contains "2,500" but not "FIN-003". Each rule has all four fields.

### FR2: Find closest handbook passages by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked by similarity.

**How:** The `search()` function in `handbook_search.py` embeds the question using `embed_question()`, queries the ChromaDB collection from `open_collection()`, and calculates a similarity score for each passage.

**Score calculation:** `max(0, min(1, 1 - cosine_distance))` - clamped between 0 (completely different) and 1 (identical).

**Returns:** A list of up to TOP_K dicts, best match first, each containing:
- `rule_id`, `title`, `text`, `source`: From passage metadata
- `score`: Similarity score from 0 to 1

**Test:** When the fake embedder points at FIN-003, the search returns FIN-003 first with score > 0.99. All passages are sorted best-first with scores in [0, 1].

### FR3: Filter rule IDs to prevent hallucinated sources
**What:** Extract only the rule IDs from Gemini's reply that the search actually found, in the order the reply first mentions them.

**How:** The `found_rule_ids()` function in `handbook_search.py` scans the reply using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`), matches each ID case-sensitively against the passages' rule IDs, and preserves order without duplicates.

**Returns:** A list of rule IDs (strings) that appear in both the reply and the search results, in first-appearance order.

**Test:** If the reply mentions "FIN-099 and FIN-001" but the search only found ["FIN-001", "FIN-003"], return ["FIN-001"]. Made-up FIN-099 is filtered out.

## Guardrails

### G1: Never show fabricated rule IDs as sources
**Risk:** Gemini might cite a non-existent rule (e.g., FIN-099) in its reply, misleading users and breaking trust.

**Enforcement:** `found_rule_ids()` acts as a filter, checking every rule ID in the reply against the search results. Only IDs that the search actually returned appear in the citations list that `handler.py` builds. The UI shows these citations as "Sources".

**Verification:** Test that a reply mentioning both FIN-001 (real) and FIN-099 (fake) only shows FIN-001 in citations. Run `uv run ask.py "What does rule FIN-099 say?"` and confirm no citation for FIN-099 appears.

### G2: Preserve text boundaries between rules
**Risk:** If a rule's text includes the next rule's content, the search could return wrong information.

**Enforcement:** `split_into_rules()` stops each rule's text at the start of the next `### **RULE-ID` heading, using regex to find boundaries. The last rule (AUTO-001) includes content to the end of file since no heading follows it.

**Verification:** Test that FIN-001's text field does not contain "FIN-003" or any other rule's heading. Each rule is independent.

### G3: Handle missing index gracefully
**Risk:** If the handbook index hasn't been built, searches should fail clearly rather than returning empty or wrong results.

**Enforcement:** The given `open_collection()` raises a `FileNotFoundError` with a clear message: "The handbook index is missing. Please run: uv run build_index.py". The `search()` function does not catch this error, letting it propagate so users see the fix.

**Verification:** Delete `chroma_data/` and run `uv run ask.py "test"`. The error message tells the user to run `build_index.py`.

## How Requirements Will Be Tested

1. **Unit tests (locked):** `uv run pytest tests/test_module2.py` must pass all tests:
   - Handbook splits into 12 rules
   - Each rule has complete fields (rule_id, title, text, full_content)
   - Search returns passages best-first with scores 0-1
   - Only real rule IDs appear in filtered list
   - Made-up rule IDs are excluded from citations

2. **Integration test (build index):** `uv run build_index.py` completes with output "Rules indexed: 12"

3. **End-to-end test (real question):** `uv run ask.py "What is my meal limit?" --as E012` returns a reply citing FIN-001, with citations showing only rules mentioned in the reply.

4. **Hallucination prevention test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` returns a reply with no citation for FIN-099.

5. **System validation:** `uv run check.py` passes all 8 checks including "Handbook Index (Module 2)".
