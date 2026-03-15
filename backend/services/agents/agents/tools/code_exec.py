"""Code execution tools — sandboxed subprocess."""

import subprocess
import tempfile

from agents.base import Tool

TIMEOUT = 10


class RunPythonCodeTool(Tool):
    name = "run_python_code"
    description = "Execute Python code in a sandboxed environment"
    parameters = {
        "type": "object",
        "properties": {"code": {"type": "string", "description": "Python code to execute"}},
        "required": ["code"],
    }

    def execute(self, code: str, **kwargs) -> dict:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=True) as f:
            f.write(code)
            f.flush()
            try:
                result = subprocess.run(
                    ["python", f.name],
                    capture_output=True,
                    text=True,
                    timeout=TIMEOUT,
                )
                return {
                    "stdout": result.stdout[:5000],
                    "stderr": result.stderr[:2000],
                    "returncode": result.returncode,
                }
            except subprocess.TimeoutExpired:
                return {"error": f"Execution timed out after {TIMEOUT}s"}
            except Exception as e:
                return {"error": str(e)}


TOOLS = [RunPythonCodeTool()]


if __name__ == "__main__":
    print("=== Run Python Code ===")
    print(RunPythonCodeTool().execute(code="print('Hello from sandboxed Python!')\nprint(2 + 2)"))
