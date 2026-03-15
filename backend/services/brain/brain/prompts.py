"""All prompt templates for the brain service."""

from pathlib import Path

_DIR = Path(__file__).parent / "prompts"


def _load(name: str) -> str:
    return (_DIR / name).read_text()


SKILL_LIST = _load("skill_list.md")
PLANNER_SYSTEM_PROMPT = _load("planner.md").format(skill_list=SKILL_LIST)
ORCHESTRATOR_EVAL_PROMPT = _load("orchestrator.md")
COMPOSE_PROMPT = _load("composer.md")


if __name__ == "__main__":
    print("=== SKILL_LIST (first 200 chars) ===")
    print(SKILL_LIST[:200])
    print("\n=== PLANNER_SYSTEM_PROMPT (first 200 chars) ===")
    print(PLANNER_SYSTEM_PROMPT[:200])
    print("\n=== ORCHESTRATOR_EVAL_PROMPT (first 200 chars) ===")
    print(ORCHESTRATOR_EVAL_PROMPT[:200])
    print("\n=== COMPOSE_PROMPT (first 200 chars) ===")
    print(COMPOSE_PROMPT[:200])
