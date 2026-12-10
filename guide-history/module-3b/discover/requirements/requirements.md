# Module 3b: Requirements

## Goal
Add two guardrails to FinnacleDesk: a pre-flight guard that refuses questions about other employees' claims before any AI call, and an agent loop that stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard against unauthorized queries
`guard.refusal_for(text, asker_id)` checks the message text for employee IDs (pattern: E followed by exactly 3 digits, case-insensitive). If the text contains any employee ID other than the asker's own ID, return `{"title": "...", "reason": "..."}` with a clear explanation. Otherwise return `None` to allow the message through.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns `None`. `guard.refusal_for("What is my meal limit?", "E012")` returns `None`.

### FR2: Agentic loop with model and tools
`agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- **Model step**: calls `call_model()` with the conversation and available tools; appends the AI step to state; increments AI call count; appends the model's reply to the conversation.
- **Tool step**: calls each requested tool with `call_tool()`; records each tool call and its result in state; appends the tool reply to the conversation.
- **Routing edge**: after the model step, go to the tool step if the model asked for tools AND fewer than 4 AI calls have been made; otherwise end. After the tool step, always go back to the model step.

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` with a fake model that asks for tools once returns `{"reply": "...", "steps": [{"kind": "ai", ...}, {"kind": "tool", ...}, {"kind": "ai", ...}], "ai_calls": 2, ...}`.

### FR3: Steps in chronological order
The returned `steps` list shows what happened in the order it happened: AI call 1, tool call(s), AI call 2, tool call(s), etc. Each step has a `kind` ("ai", "tool", "search") and a `title`.

**Test:** A message that triggers one tool call returns steps `["ai", "tool", "ai"]` in that order. The test `test_the_steps_are_in_the_order_they_happened` checks this.

### FR4: Stop after 4 AI calls
The agent makes at most 4 calls to the AI model for one message. If the 4th call asks for tools, those tools are NOT called. The reply is whatever the state holds at that moment (empty string if the model never gave a text answer).

**Test:** A fake model that asks for tools 100 times makes at most 4 AI calls. The test `test_the_agent_stops_after_four_ai_calls` checks `model.calls <= 4`.

## Guardrails (what must never happen)

### GR1: Another employee's claims are never exposed
The guard runs in `handler.py` before the agent, so a message naming another employee's ID never reaches the AI model or any tool. The guard's check is in Python code (regex pattern matching), not in a prompt, so it cannot be talked around.

**Enforcement:** `handler.py` already calls `guard.refusal_for()` first. If it returns a dict, `handler.py` returns a refusal response with no AI call and no tool call. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies this.

### GR2: A confused model cannot loop forever and spend money
The agent's routing edge checks the AI call count in state before allowing another loop. After 4 AI calls, the edge always goes to END, even if the model asked for more tools.

**Enforcement:** The edge's condition is `state["ai_calls"] < MAX_AI_CALLS and len(state.get("tool_calls", [])) > 0`. This is code, not a prompt. The test `test_the_agent_stops_after_four_ai_calls` verifies this.

## How each requirement is tested

| Requirement | Test method |
|-------------|-------------|
| FR1: Guard refuses other IDs | `test_the_guard_refuses_another_employees_id` with parametrized inputs (E012, e012, E013) |
| FR1: Guard allows own ID or none | `test_the_guard_lets_through_no_id_or_the_askers_own` with parametrized inputs |
| FR2: Agent loop structure | `test_the_agent_calls_the_tool_then_answers` checks reply, ai_calls, and tool_results |
| FR3: Steps in order | `test_the_steps_are_in_the_order_they_happened` checks step kinds = ["ai", "tool", "ai"] |
| FR4: 4 AI call limit | `test_the_agent_stops_after_four_ai_calls` with a model that never stops |
| GR1: Refusal before AI | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks model.calls == 0 |
| GR2: Loop limit enforced | Same test as FR4, checks the agent stops even with 100 tool requests |
| Integration | `test_two_messages_in_a_row_through_the_chat_page` sends two messages via POST /api/chat |
| Real use | Success criteria: `ask.py` commands with real MCP server and real Gemini |

## Out of scope
- Conversation memory (history) across messages - in the full build only
- Questions back to the user for clarification - not in this module
- YAML allow-list of approved employee pairs - not in this module
- Retry logic for failed tool calls - tools fail once, error goes to model, model decides
