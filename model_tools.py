"""The AI model and tool helpers the agent uses. You don't need to change this file.

- call_model() makes one traced Gemini call that may ask for tools. Gemini 3 needs its own
  reply (the Content object, with its thought signatures) passed back unchanged in the next
  call, so call_model() returns that Content for you to keep in the conversation.
- call_tool() calls an MCP tool with who is asking in the request's _meta.
- tool_reply() turns a tool's result into the message Gemini expects next.
- ai_step() and tool_step() make the "What I did" lines in the shape the chat page shows.
"""

import os
import time
from asyncio import Lock

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError
from langsmith import traceable
from mcp import ClientSession
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from mcp_runtime import call_tool  # noqa: F401  (re-exported for the agent)

load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"

# Reuse the same client instance across calls to avoid connection overhead
_client = None
_rate_limit_lock = Lock()
_last_call_time = 0
_min_interval_seconds = 1.0  # Minimum time between API calls to avoid rate limiting


def _get_client():
    """Get or create the Gemini client singleton."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        _client = genai.Client(api_key=api_key)
    return _client


SYSTEM_INSTRUCTION = (
    "You are FinnacleDesk, the FinWorks Finance help desk. Use the tools to answer. "
    "For a Finance rule question, search the handbook and cite the rule ID (for example FIN-001) "
    "from the passages only. For a question about the employee's own claims, read their claims. "
    "If the tools don't answer the question, say so and suggest the Finance team. "
    "Only if the question has nothing to do with FinWorks rules, expenses or claims (for example sport, news "
    "or general knowledge), say instead: \"I only handle FinWorks expense and Finance policy questions "
    "from the handbook. This question is outside my scope.\" Keep answers short."
)


async def list_tools(session: ClientSession) -> list[dict]:
    """The MCP server's tools, as name, description and input schema."""
    listed = await session.list_tools()
    return [{"name": t.name, "description": t.description or "", "input_schema": t.inputSchema} for t in listed.tools]


def _is_retryable_error(exception):
    """Check if an error should be retried.
    
    Don't retry:
    - 400 Bad Request (client error, won't fix by retrying)
    - 429 Resource Exhausted (quota issue, won't fix by retrying immediately)
    - Other 4xx client errors
    
    Retry:
    - 500+ server errors (transient)
    - Network errors
    """
    if isinstance(exception, ClientError):
        # Don't retry client errors (4xx) including quota exhaustion (429)
        if 400 <= exception.status_code < 500:
            return False
    # Retry server errors and network issues
    return True


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception(_is_retryable_error),
    reraise=True
)
async def _generate(contents, config):
    """Make one Gemini API call with retry logic for transient errors only."""
    global _last_call_time
    
    # Simple rate limiting: ensure minimum interval between calls
    async with _rate_limit_lock:
        elapsed = time.time() - _last_call_time
        if elapsed < _min_interval_seconds:
            wait_time = _min_interval_seconds - elapsed
            await __import__('asyncio').sleep(wait_time)
        _last_call_time = time.time()
    
    client = _get_client()
    try:
        return await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config
        )
    except ClientError as e:
        # Enhance error message for quota issues
        if e.status_code == 429:
            raise ClientError(
                e.status_code,
                e.details,
                e.response,
                message=f"Gemini API quota exhausted. Status: {e.status_code}. "
                        f"Check your quota at https://aistudio.google.com/app/apikey"
            ) from e
        raise


@traceable(run_type="llm", name="gemini_agent_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
async def call_model(contents: list[types.Content], tools: list[dict]) -> dict:
    """One AI call. Returns:
    - content: Gemini's own reply; append it to the conversation unchanged;
    - text: the reply's text ("" when it only asks for tools);
    - tool_calls: the tools it asks for (each has .name, .args and .id);
    - usage_metadata: input_tokens, output_tokens and total_tokens (shown in LangSmith);
    - seconds: how long the call took.
    """
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=[types.Tool(function_declarations=[
            types.FunctionDeclaration(name=t["name"], description=t["description"],
                                      parameters_json_schema=t["input_schema"])
            for t in tools
        ])],
    )
    start = time.time()
    response = await _generate(contents, config)
    content = response.candidates[0].content
    parts = content.parts or []
    usage = response.usage_metadata
    return {
        "content": content,
        "text": "".join(p.text for p in parts if p.text and not p.thought).strip(),
        "tool_calls": [p.function_call for p in parts if p.function_call],
        "usage_metadata": {
            "input_tokens": usage.prompt_token_count or 0,
            "output_tokens": usage.candidates_token_count or 0,
            "total_tokens": usage.total_token_count or 0,
        },
        "seconds": round(time.time() - start, 2),
    }


def tool_reply(calls_and_results: list[tuple]) -> types.Content:
    """The message that gives Gemini the tool results: a list of (tool_call, result_or_error)."""
    parts = []
    for call, result in calls_and_results:
        response = {"error": str(result)} if isinstance(result, Exception) else {"result": result}
        parts.append(types.Part(function_response=types.FunctionResponse(id=call.id, name=call.name, response=response)))
    return types.Content(role="user", parts=parts)


def ai_step(number: int, result: dict) -> dict:
    return {"kind": "ai", "title": f"Asked Gemini (AI call {number})",
            "seconds": result["seconds"], "tokens": result["usage_metadata"]["total_tokens"]}


def tool_step(name: str, result, seconds: float) -> dict:
    if isinstance(result, Exception):
        return {"kind": "tool", "title": f"Called {name} (failed)", "detail": str(result)[:120], "seconds": seconds}
    kind = "search" if name == "search_handbook" else "tool"
    count = len(result) if isinstance(result, list) else 0
    return {"kind": kind, "title": f"Called {name}", "detail": f"{count} result" + ("" if count == 1 else "s"), "seconds": seconds}
