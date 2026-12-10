# Module 3b: Execution Plan

## Files to change

### 1. `guard.py` - the pre-flight guard
**What changes:** Fill in `refusal_for(text, asker_id)`.
**Why:** This function runs before any AI call to block questions about other employees' claims.
**How:** Use a regex to find all employee IDs (E + 3 digits, case-insensitive) in the text. If any ID is not the asker's ID, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`. Otherwise return `None`.

### 2. `agent.py` - the agentic loop
**What changes:** Fill in `answer(session, text, asker_id)`.
**Why:** This function implements the agent loop: model decides which tool to call, tools run, model sees results and answers.
**How:** Build a LangGraph StateGraph with:
- **State schema:** TypedDict with conversation (list of Content), reply (str), steps (list), ai_calls (int), tool_results (list), and token counts.
- **Model node:** List tools with `list_tools()`, call `call_model()`, append the AI step, increment ai_calls, update tokens, store reply text and tool calls, append the model's Content to conversation.
- **Tool node:** For each tool call, call `call_tool()`, append the tool step, store the result. Append `tool_reply()` to conversation.
- **Routing edge:** After model node, if `state["ai_calls"] < 4` and tool calls exist, go to tool node. Otherwise END. After tool node, always go to model node.
- **Return:** Extract reply, steps, ai_calls, tokens, and tool_results from final state.

## Tests to write

No new test files needed. The locked test file `tests/test_module3b.py` covers all requirements:
- Guard: refuses other IDs (E012, e012, E013), allows own ID or no ID
- Agent: calls tools then answers, steps in order, tokens summed, stops after 4 AI calls
- Integration: refused message makes no AI/tool call, two messages through chat page route

## What I will not do

- Conversation memory across messages - not in this module
- Questions back to the user - not in this module  
- YAML allow-list - not in this module
- Retry logic for failed tools - errors go to the model as-is
- Changes to any given file (handler.py, model_tools.py, mcp_runtime.py, test_module3b.py)

## Order of work

1. Implement `guard.refusal_for()` - simpler function, no dependencies
2. Implement `agent.answer()` - needs LangGraph state and graph setup
3. Run `uv run pytest tests/test_module3b.py` to verify unit tests
4. Run the success criteria commands with `ask.py` to verify end-to-end
5. Run `uv run check.py` to verify the whole desk still works
