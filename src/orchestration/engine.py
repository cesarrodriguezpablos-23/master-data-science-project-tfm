"""Dependency-aware execution engine for SmartRecruit AI."""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from time import perf_counter
from typing import Callable
from uuid import uuid4

import json
import re


SCHEMA_VERSION = "1.0.0"


class TaskStatus(StrEnum):

    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


def utc_now():

    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class Task:

    name: str
    action: Callable
    dependencies: tuple[str, ...] = ()

    def __post_init__(self):

        if not isinstance(self.name, str):
            raise ValueError("Invalid task name.")

        if not re.fullmatch(
            r"[a-z][a-z0-9_]{0,63}",
            self.name,
        ):
            raise ValueError("Invalid task name.")

        if not callable(self.action):
            raise ValueError("Task action must be callable.")

        if not isinstance(self.dependencies, tuple):
            raise ValueError("Dependencies must be a tuple.")

        if not all(
            isinstance(item, str)
            for item in self.dependencies
        ):
            raise ValueError("Invalid dependency name.")

        if len(set(self.dependencies)) != len(
            self.dependencies
        ):
            raise ValueError("Duplicate dependencies.")

        if self.name in self.dependencies:
            raise ValueError("Self dependency detected.")


class OrchestrationEngine:

    def __init__(self, tasks):

        tasks = tuple(tasks)

        if not tasks:
            raise ValueError("At least one task is required.")

        self.tasks = {}

        for task in tasks:

            if not isinstance(task, Task):
                raise TypeError("Invalid task definition.")

            if task.name in self.tasks:
                raise ValueError("Duplicate task name.")

            self.tasks[task.name] = task

        self.execution_order = self._resolve_order()

    def _resolve_order(self):

        for task in self.tasks.values():

            for dependency in task.dependencies:

                if dependency not in self.tasks:
                    raise ValueError(
                        "Unknown task dependency."
                    )

        visited = set()
        visiting = set()
        order = []

        def visit(name):

            if name in visiting:
                raise ValueError(
                    "Cyclic dependency detected."
                )

            if name in visited:
                return

            visiting.add(name)

            for dependency in (
                self.tasks[name].dependencies
            ):
                visit(dependency)

            visiting.remove(name)
            visited.add(name)
            order.append(name)

        for name in self.tasks:
            visit(name)

        return tuple(order)

    def run(self):

        run_id = uuid4().hex

        started_at = utc_now()
        started = perf_counter()

        results = {}

        for name in self.execution_order:

            task = self.tasks[name]

            blocked = [
                dependency
                for dependency in task.dependencies
                if results[dependency]["status"]
                != TaskStatus.SUCCESS
            ]

            if blocked:

                results[name] = {
                    "status": TaskStatus.SKIPPED,
                    "dependencies": list(
                        task.dependencies
                    ),
                    "blocked_by": blocked,
                    "started_at_utc": None,
                    "finished_at_utc": None,
                    "duration_seconds": 0.0,
                    "error_code": None,
                }

                continue

            task_started_at = utc_now()
            task_started = perf_counter()

            status = TaskStatus.SUCCESS
            error_code = None

            try:

                task.action()

            except Exception:

                status = TaskStatus.FAILED
                error_code = "TASK_EXECUTION_FAILED"

            results[name] = {
                "status": status,
                "dependencies": list(
                    task.dependencies
                ),
                "blocked_by": [],
                "started_at_utc": task_started_at,
                "finished_at_utc": utc_now(),
                "duration_seconds": round(
                    perf_counter() - task_started,
                    6,
                ),
                "error_code": error_code,
            }

        counts = {
            status.value: sum(
                result["status"] == status
                for result in results.values()
            )
            for status in TaskStatus
        }

        successful = (
            counts["success"] == len(self.tasks)
        )

        report = {
            "schema_version": SCHEMA_VERSION,
            "run_id": run_id,
            "started_at_utc": started_at,
            "finished_at_utc": utc_now(),
            "duration_seconds": round(
                perf_counter() - started,
                6,
            ),
            "execution_status": (
                "completed"
                if successful
                else "failed"
            ),
            "execution_order": list(
                self.execution_order
            ),
            "task_count": len(self.tasks),
            "task_counts": counts,
            "tasks": results,
            "raw_task_outputs_included": False,
            "exception_messages_included": False,
            "automatic_retraining_allowed": False,
            "automatic_promotion_allowed": False,
            "deployment_approved": False,
            "deployment_decision": "NO-GO",
            "human_review_required": True,
        }

        json.dumps(report, allow_nan=False)

        return report
