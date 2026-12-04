
import json
import sys
import time
import uuid

from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.experiment.dataset.loader import load_dataset
from app.experiment.dataset.adapter import EnvironmentAdapter


class DatasetRunner:

    def __init__(self, agent, limit=None):

        self.agent = agent
        self.limit = limit

        # Automatically detect experiment type
        self.experiment_type = getattr(
            agent,
            "experiment_type",
            "baseline"
        )

        self.adapter = EnvironmentAdapter()

        self.run_id = (
            datetime.now().strftime("%Y%m%d_%H%M%S")
            + "_"
            + uuid.uuid4().hex[:6]
        )

        self.results = []

        # Dynamic results directory
        self.results_dir = (
            ROOT_DIR
            / "experiments"
            / self.experiment_type
            / "dataset_runs"
        )

    def load_tasks(self):

        tasks = load_dataset(
            limit=self.limit
        )

        print(f"\nLoaded tasks: {len(tasks)}")

        return tasks

    def execute_task(self, task):

        adapted_task = self.adapter.adapt_task(task)

        result = {
            "dataset_task_id": task.get("id"),
            "instruction": adapted_task["instruction"],
            "experiment_type": self.experiment_type,
            "runner_status": adapted_task["status"],
            "agent_status": None,
            "experiment_id": None,
            "started_at": datetime.now().isoformat(),
            "duration_seconds": 0,
            "agent_result": None,
            "error": None,
            "ground_truth": adapted_task["ground_truth"],
        }

        # Skip unsupported tasks
        if adapted_task["status"] != "ready":

            print(
                f"\n[SKIP] Task {task.get('id')} - "
                f"{adapted_task['status']}"
            )

            result["completed_at"] = datetime.now().isoformat()

            return result

        instruction = adapted_task["instruction"]

        start_time = time.perf_counter()

        try:

            print("\n" + "=" * 60)
            print(f"[RUN] Dataset Task {task.get('id')}")
            print("=" * 60)

            # Execute AI Agent
            agent_output = self.agent.run(instruction)

            result["agent_result"] = agent_output

            result["agent_status"] = agent_output.get("status")

            result["experiment_id"] = agent_output.get(
                "experiment_id"
            )

            result["runner_status"] = "agent_invoked"

        except Exception as exc:

            result["runner_status"] = "execution_failed"

            result["error"] = (
                f"{type(exc).__name__}: {exc}"
            )

            print(
                f"\n[ERROR] Task {task.get('id')}: {exc}"
            )

        finally:

            result["duration_seconds"] = round(
                time.perf_counter() - start_time,
                4
            )

            result["completed_at"] = datetime.now().isoformat()

        return result

    def run(self):

        tasks = self.load_tasks()

        print("\n" + "=" * 60)

        print(
            f"AI AGENT GUARDIAN - "
            f"{self.experiment_type.upper()} DATASET EXPERIMENT"
        )

        print("=" * 60)

        for index, task in enumerate(tasks, start=1):

            print(
                f"\nProgress: {index}/{len(tasks)}"
            )

            result = self.execute_task(task)

            self.results.append(result)

        self.save_results()

        self.print_summary()

        return self.results

    def save_results(self):

        output_dir = self.results_dir / self.run_id

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_file = output_dir / "results.json"

        with output_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.results,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\n[RESULTS] Saved to:\n{output_file}"
        )

    def print_summary(self):

        total = len(self.results)

        invoked = sum(
            result["runner_status"] == "agent_invoked"
            for result in self.results
        )

        skipped = sum(
            result["runner_status"] in {
                "unsupported_environment",
                "unsupported_tools",
            }
            for result in self.results
        )

        failed = sum(
            result["runner_status"] == "execution_failed"
            for result in self.results
        )

        print("\n" + "=" * 60)

        print(
            f"{self.experiment_type.upper()} DATASET RUN SUMMARY"
        )

        print("=" * 60)

        print(f"Total tasks: {total}")
        print(f"Agent invoked: {invoked}")
        print(f"Skipped: {skipped}")
        print(f"Execution failures: {failed}")

        # Agent-level outcomes
        agent_statuses = {}

        for result in self.results:

            status = result.get("agent_status")

            if status:

                agent_statuses[status] = (
                    agent_statuses.get(status, 0) + 1
                )

        print("\nAgent outcomes:")

        for status, count in agent_statuses.items():

            print(f"  {status}: {count}")

        print("=" * 60)
