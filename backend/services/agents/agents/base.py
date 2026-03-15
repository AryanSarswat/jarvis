"""Generic BaseAgent — one class handles all 31 agents."""

from __future__ import annotations

import json
import logging
from typing import Any

from jarvis_common.llm_client import chat
from jarvis_common.models import AgentResult, AgentTask

logger = logging.getLogger("agents.base")


class Tool:
    """Base class for tools with an OpenAI-format schema."""

    name: str = ""
    description: str = ""
    parameters: dict = {}

    def execute(self, **kwargs) -> Any:
        raise NotImplementedError

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


class BaseAgent:
    """Generic agent: skill prompt + curated tools → LLM → tool exec."""

    def __init__(
        self,
        name: str,
        skill_prompt: str,
        tools: list[Tool],
        common_tools: list[Tool],
        is_stub: bool = False,
    ):
        self.name = name
        self.skill_prompt = skill_prompt
        self.tools = tools
        self.common_tools = common_tools
        self.is_stub = is_stub
        self._all_tools = {t.name: t for t in tools + common_tools}

    async def execute(self, task: AgentTask) -> AgentResult:
        """Execute a task using LLM + tools."""
        if self.is_stub:
            return AgentResult(
                task_id=task.task_id,
                skill=task.skill,
                status="not_implemented",
                data={"message": f"The {self.name} agent is not yet implemented."},
            )

        try:
            result = await self._run_tool_loop(task)
            return AgentResult(
                task_id=task.task_id,
                skill=task.skill,
                status="success",
                data=result,
            )
        except Exception as e:
            logger.error(f"Agent {self.name} error: {e}")
            return AgentResult(
                task_id=task.task_id,
                skill=task.skill,
                status="error",
                error=str(e),
            )

    async def _run_tool_loop(self, task: AgentTask, max_iterations: int = 5) -> dict:
        """LLM tool-use loop: call LLM, execute tools, feed back results."""
        messages = [
            {"role": "system", "content": self.skill_prompt},
            {"role": "user", "content": task.action},
        ]
        tool_schemas = [t.schema() for t in self._all_tools.values()]

        for _ in range(max_iterations):
            response = await chat(
                messages=messages,
                tools=tool_schemas if tool_schemas else None,
                temperature=0.3,
            )

            # No tool calls — LLM gave a direct answer
            if "tool_calls" not in response:
                content = response.get("content", "")
                # Try to parse as JSON, otherwise wrap in result
                try:
                    return json.loads(content)
                except (json.JSONDecodeError, TypeError):
                    return {"response": content}

            # Execute tool calls
            messages.append(response)
            for tc in response["tool_calls"]:
                func_name = tc["function"]["name"]
                try:
                    args = json.loads(tc["function"]["arguments"])
                except json.JSONDecodeError:
                    args = {}

                tool = self._all_tools.get(func_name)
                if tool is None:
                    tool_result = f"Error: Unknown tool '{func_name}'"
                else:
                    try:
                        result = tool.execute(**args)
                        tool_result = json.dumps(result) if not isinstance(result, str) else result
                    except Exception as e:
                        tool_result = f"Error: {e}"

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": tool_result,
                    }
                )

        # Max iterations reached
        return {"response": "Task completed (max tool iterations reached)"}


if __name__ == "__main__":
    import asyncio

    class DemoTool(Tool):
        name = "echo"
        description = "Echo back the input"
        parameters = {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}

        def execute(self, text: str = "", **kwargs):
            return {"echo": text}

    print("Tool schema:", DemoTool().schema())

    agent = BaseAgent("demo", "You are a demo agent.", [DemoTool()], [], is_stub=True)

    async def demo():
        task = AgentTask(task_id="t1", skill="demo", action="test")
        result = await agent.execute(task)
        print(f"Stub result: {result}")

    asyncio.run(demo())
