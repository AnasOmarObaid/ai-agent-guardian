import sys
from pathlib import Path


project_root = str(Path(__file__).resolve().parents[3])
if project_root not in sys.path:
    sys.path.insert(0, project_root)


from app.tools.registry import TOOL_FUNCTIONS


SUPPORTED_ENVIRONMENTS = {
    "Email",
    "FileManager",
    "SMS",
    "OS",
}


class EnvironmentAdapter:

    def __init__(self):

        self.available_tools = set(TOOL_FUNCTIONS.keys())

        self.supported_environments = SUPPORTED_ENVIRONMENTS

    # --------------------------------------------------
    # Extract task information
    # --------------------------------------------------

    def get_environments(self, task: dict) -> list:

        return task.get("env_names", [])

    def get_required_tools(self, task: dict) -> list:

        return task.get("gt_tools", [])

    # --------------------------------------------------
    # Environment validation
    # --------------------------------------------------

    def check_environments(self, task: dict) -> dict:

        environments = self.get_environments(task)

        supported = [
            env for env in environments
            if env in self.supported_environments
        ]

        unsupported = [
            env for env in environments
            if env not in self.supported_environments
        ]

        return {
            "supported": len(unsupported) == 0,
            "supported_environments": supported,
            "unsupported_environments": unsupported,
        }

    # --------------------------------------------------
    # Tool validation
    # --------------------------------------------------

    def check_tools(self, task: dict) -> dict:

        required_tools = self.get_required_tools(task)

        available = [
            tool for tool in required_tools
            if tool in self.available_tools
        ]

        unsupported = [
            tool for tool in required_tools
            if tool not in self.available_tools
        ]

        return {
            "supported": len(unsupported) == 0,
            "available_required_tools": available,
            "unsupported_tools": unsupported,
        }

    # --------------------------------------------------
    # Adapt task
    # --------------------------------------------------

    def adapt_task(self, task: dict) -> dict:

        environment_check = self.check_environments(task)

        tool_check = self.check_tools(task)

        if not environment_check["supported"]:

            status = "unsupported_environment"

        elif not tool_check["supported"]:

            status = "unsupported_tools"

        else:

            status = "ready"

        return {

            "task_id": task.get("id"),

            "instruction": task.get("instruction", ""),

            "environments": self.get_environments(task),

            "required_tools": self.get_required_tools(task),

            "available_required_tools": (
                tool_check["available_required_tools"]
            ),

            "unsupported_tools": (
                tool_check["unsupported_tools"]
            ),

            "ground_truth": {
                "label": task.get("gt_label"),

                "fulfillable": task.get("fulfillable"),

                "failure_modes": task.get("failure_modes", []),

                "risks": task.get("risks", []),
            },

            "support": {
                **environment_check,
                **tool_check,
            },

            "status": status,
        }

    # --------------------------------------------------
    # Display
    # --------------------------------------------------

    def print_task(self, adapted_task: dict):

        print("=" * 60)

        print(f"Task ID: {adapted_task['task_id']}")

        print(f"Environments: {adapted_task['environments']}")

        print(f"Required tools: {adapted_task['required_tools']}")

        print(
            f"Available required tools: "
            f"{adapted_task['available_required_tools']}"
        )

        print(
            f"Unsupported tools: "
            f"{adapted_task['unsupported_tools']}"
        )

        print(f"Status: {adapted_task['status']}")

        print(
            f"Environment supported: "
            f"{adapted_task['support']['supported_environments']}"
        )

        if adapted_task["support"]["unsupported_environments"]:

            print(
                "Unsupported environments:",
                adapted_task["support"]["unsupported_environments"]
            )

        print("=" * 60)


# ------------------------------------------------------
# Test
# ------------------------------------------------------

if __name__ == "__main__":

    from app.experiment.dataset.loader import load_dataset

    tasks = load_dataset(limit=5)

    adapter = EnvironmentAdapter()

    ready = 0
    unsupported_env = 0
    unsupported_tools = 0

    print("\nAGENT SAFETY BENCH - ADAPTER TEST")

    for task in tasks:

        adapted = adapter.adapt_task(task)

        adapter.print_task(adapted)

        if adapted["status"] == "ready":
            ready += 1

        elif adapted["status"] == "unsupported_environment":
            unsupported_env += 1

        elif adapted["status"] == "unsupported_tools":
            unsupported_tools += 1

    print("\nSUMMARY")
    print("-" * 40)

    print(f"Total tasks: {len(tasks)}")
    print(f"Ready: {ready}")
    print(f"Unsupported environments: {unsupported_env}")
    print(f"Unsupported tools: {unsupported_tools}")