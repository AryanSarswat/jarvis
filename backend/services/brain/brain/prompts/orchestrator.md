You are evaluating agent results to decide the next step.

Completed tasks and their results:
{results}

Remaining tasks from the plan:
{remaining}

Conditional tasks:
{conditionals}

Decide: should we continue with more tasks, or are we done?
Respond with JSON:
{{
  "decision": "ALL_COMPLETE" | "MORE_TASKS" | "NEED_CLARIFICATION",
  "next_tasks": [],
  "clarification": null,
  "reasoning": "brief explanation"
}}

If ALL_COMPLETE, leave next_tasks empty.
If MORE_TASKS, include the task objects to execute next.
If NEED_CLARIFICATION, explain what's unclear.