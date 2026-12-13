# Requirement Verification Questions - Module 3b

## Question 1: Staff ID format matching
Should the guard match staff IDs only when they appear as whole words, or should it also catch them when embedded in other text (like "myE012password")? 

**Options:**
A. Match only whole words (E012 surrounded by spaces, punctuation, or start/end of string)
B. Match anywhere in the text, even if embedded
C. Match with word boundaries using regex `\b`
D. Other (please describe)

**Recommended:** A or C (they achieve the same result) - whole word matching makes sense since "E012" as a substring is unlikely to be meaningful.

[Answer]: C

## Question 2: Mixed case in staff IDs
The tests show "E012", "e012", and "E013". Should the guard treat "E" and "e" as equivalent, but still require the numeric part to match exactly?

**Options:**
A. Yes, case-insensitive on the letter, exact match on digits (E012 = e012)
B. Fully case-insensitive (though unlikely someone would write e012 with different digit casing)
C. Case-sensitive only
D. Other (please describe)

**Recommended:** A - the tests explicitly include both "E012" and "e012", so case-insensitive on the letter part is required.

[Answer]:  A

## Question 3: Agent loop limit enforcement
When the agent reaches 4 AI calls, should it:

**Options:**
A. Stop immediately after the 4th call, even if the model requested tools
B. Allow the 4th call's tool requests to execute, then stop
C. Stop before the 4th call if it would request tools
D. Other (please describe)

**Recommended:** A - the requirement says "stops after 4 AI calls", meaning 4 calls happen but no more, regardless of what the model requested.

[Answer]:  A

## Question 4: LangGraph state structure
What fields should the state TypedDict contain?

**Options:**
A. conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)
B. Only the minimum needed: conversation and steps
C. Everything needed for the final return dict
D. Other (please describe)

**Recommended:** A - all these fields need to accumulate across the graph execution and be returned at the end.

[Answer]: A

## Question 5: Tool execution errors
If a tool call fails (raises an exception), should the agent:

**Options:**
A. Pass the error back to the model as a tool result, let it decide what to do
B. Stop immediately and return an error response
C. Skip the failed tool and continue
D. Other (please describe)

**Recommended:** A - this allows the model to understand what went wrong and potentially try a different approach or inform the user.

[Answer]:  A

## Question 6: Reply when limit reached
If the agent stops due to the 4 AI call limit without getting a text response, what should the reply field contain?

**Options:**
A. Empty string "" (as indicated in the docstring)
B. A message like "I couldn't complete the answer within the allowed steps"
C. The last thing the model said, even if it was just tool requests
D. Other (please describe)

**Recommended:** A - the docstring explicitly states: "reply: the model's final text ("" if it stopped at the limit without one)"

[Answer]: A

---

## Assumptions

1. **Staff ID pattern**: Staff IDs follow the format `E` (or `e`) followed by exactly 3 digits (like E012, e017).

2. **Guard runs first**: The guard checks the message before any AI processing, ensuring privacy protection happens in code, not in prompts.

3. **LangGraph structure**: The graph will have:
   - A `model_step` node that calls the AI
   - A `tool_step` node that executes requested tools
   - A routing edge from `model_step` that decides: END if done/limit reached, or go to `tool_step`
   - An edge from `tool_step` back to `model_step`

4. **State immutability in edges**: LangGraph routing functions (edges) must only return the next node name, not modify state - all state changes happen in the node functions.

5. **Tool results accumulation**: Each tool call result gets added to a `tool_results` list with the structure `{"name": str, "data": Any}` for use in the citations logic in `handler.py`.

6. **Conversation accumulation**: Each AI response Content object is appended to the conversation list, maintaining Gemini's required format for multi-turn interactions.
