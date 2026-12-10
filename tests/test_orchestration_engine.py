"""Automated tests for the orchestration execution engine."""

import json

from dataclasses import FrozenInstanceError
from datetime import datetime
from uuid import UUID

import pytest

from src.orchestration.engine import (
    Task,
    TaskStatus,
    OrchestrationEngine,
    utc_now,
)


def noop():
    pass


def fail():
    raise RuntimeError("PRIVATE_SYNTHETIC_MESSAGE")


@pytest.mark.parametrize(
    "name",
    [
        "",
        None,
        123,
        "Uppercase",
        "invalid-name",
        "invalid name",
        "1task",
        "a" * 65,
    ],
)
def test_invalid_task_names(name):

    with pytest.raises(ValueError):
        Task(name, noop)


@pytest.mark.parametrize(
    "name",
    ["a", "preflight", "task_123", "a" * 64],
)
def test_valid_task_names(name):

    assert Task(name, noop).name == name


@pytest.mark.parametrize(
    "action",
    [None, 123, "invalid", []],
)
def test_invalid_actions(action):

    with pytest.raises(ValueError):
        Task("task", action)


@pytest.mark.parametrize(
    "dependencies",
    [
        None,
        ["first"],
        "first",
        (123,),
        ("first", "first"),
        ("task",),
    ],
)
def test_invalid_dependencies(dependencies):

    with pytest.raises(ValueError):
        Task("task", noop, dependencies)


def test_task_is_immutable():

    task = Task("first", noop)

    with pytest.raises(FrozenInstanceError):
        task.name = "second"


def test_empty_pipeline():

    with pytest.raises(ValueError):
        OrchestrationEngine([])


def test_invalid_task_definition():

    with pytest.raises(TypeError):
        OrchestrationEngine(["invalid"])


def test_duplicate_tasks():

    with pytest.raises(ValueError):
        OrchestrationEngine([
            Task("first", noop),
            Task("first", noop),
        ])


def test_unknown_dependency():

    with pytest.raises(ValueError):
        OrchestrationEngine([
            Task("first", noop, ("missing",)),
        ])


def test_direct_cycle():

    with pytest.raises(ValueError):
        OrchestrationEngine([
            Task("first", noop, ("second",)),
            Task("second", noop, ("first",)),
        ])


def test_indirect_cycle():

    with pytest.raises(ValueError):
        OrchestrationEngine([
            Task("first", noop, ("second",)),
            Task("second", noop, ("third",)),
            Task("third", noop, ("first",)),
        ])


def test_invalid_graph_executes_no_actions():

    executed = []

    with pytest.raises(ValueError):

        OrchestrationEngine([
            Task(
                "first",
                lambda: executed.append("first"),
                ("missing",),
            ),
        ])

    assert executed == []


def test_single_task_success():

    result = OrchestrationEngine([
        Task("first", noop),
    ]).run()

    assert result["execution_status"] == "completed"

    assert result["task_counts"] == {
        "pending": 0,
        "success": 1,
        "failed": 0,
        "skipped": 0,
    }


def test_dependencies_execute_in_order():

    executed = []

    engine = OrchestrationEngine([
        Task(
            "third",
            lambda: executed.append("third"),
            ("second",),
        ),
        Task(
            "second",
            lambda: executed.append("second"),
            ("first",),
        ),
        Task(
            "first",
            lambda: executed.append("first"),
        ),
    ])

    result = engine.run()

    assert executed == ["first", "second", "third"]

    assert result["execution_order"] == executed

    assert result["task_counts"]["success"] == 3


def test_diamond_dependency_executes_once():

    executed = []

    def action(name):

        return lambda: executed.append(name)

    engine = OrchestrationEngine([
        Task("final", action("final"), ("left", "right")),
        Task("left", action("left"), ("root",)),
        Task("right", action("right"), ("root",)),
        Task("root", action("root")),
    ])

    result = engine.run()

    assert executed == [
        "root",
        "left",
        "right",
        "final",
    ]

    assert executed.count("root") == 1

    assert result["task_counts"]["success"] == 4


def test_independent_tasks():

    executed = []

    engine = OrchestrationEngine([
        Task("first", lambda: executed.append("first")),
        Task("second", lambda: executed.append("second")),
    ])

    result = engine.run()

    assert executed == ["first", "second"]

    assert result["execution_status"] == "completed"


def test_failed_task():

    result = OrchestrationEngine([
        Task("first", fail),
    ]).run()

    assert result["execution_status"] == "failed"

    assert result["tasks"]["first"]["status"] == (
        TaskStatus.FAILED
    )

    assert result["tasks"]["first"]["error_code"] == (
        "TASK_EXECUTION_FAILED"
    )


def test_failure_blocks_dependent_task():

    executed = []

    result = OrchestrationEngine([
        Task("first", fail),
        Task(
            "second",
            lambda: executed.append("second"),
            ("first",),
        ),
    ]).run()

    assert executed == []

    assert result["tasks"]["second"]["status"] == (
        TaskStatus.SKIPPED
    )

    assert result["tasks"]["second"]["blocked_by"] == [
        "first"
    ]


def test_transitive_failure_propagation():

    result = OrchestrationEngine([
        Task("first", fail),
        Task("second", noop, ("first",)),
        Task("third", noop, ("second",)),
    ]).run()

    assert result["task_counts"]["failed"] == 1

    assert result["task_counts"]["skipped"] == 2

    assert result["tasks"]["third"]["blocked_by"] == [
        "second"
    ]


def test_multiple_failed_dependencies():

    result = OrchestrationEngine([
        Task("first", fail),
        Task("second", fail),
        Task("third", noop, ("first", "second")),
    ]).run()

    assert result["tasks"]["third"]["blocked_by"] == [
        "first",
        "second",
    ]

    assert result["task_counts"]["failed"] == 2


def test_independent_task_survives_failure():

    executed = []

    result = OrchestrationEngine([
        Task("first", fail),
        Task("second", noop, ("first",)),
        Task(
            "independent",
            lambda: executed.append("independent"),
        ),
    ]).run()

    assert executed == ["independent"]

    assert result["task_counts"]["success"] == 1

    assert result["task_counts"]["failed"] == 1

    assert result["task_counts"]["skipped"] == 1


def test_skipped_task_has_no_execution_times():

    result = OrchestrationEngine([
        Task("first", fail),
        Task("second", noop, ("first",)),
    ]).run()

    skipped = result["tasks"]["second"]

    assert skipped["started_at_utc"] is None

    assert skipped["finished_at_utc"] is None

    assert skipped["duration_seconds"] == 0.0

    assert skipped["error_code"] is None


def test_exception_message_privacy():

    result = OrchestrationEngine([
        Task("first", fail),
    ]).run()

    serialized = json.dumps(result)

    assert "PRIVATE_SYNTHETIC_MESSAGE" not in serialized

    assert result["exception_messages_included"] is False


def test_raw_output_privacy():

    result = OrchestrationEngine([
        Task(
            "first",
            lambda: {"private": "SYNTHETIC_SECRET"},
        ),
    ]).run()

    assert "SYNTHETIC_SECRET" not in json.dumps(result)

    assert result["raw_task_outputs_included"] is False


def test_unique_execution_identifiers():

    engine = OrchestrationEngine([
        Task("first", noop),
    ])

    first = engine.run()
    second = engine.run()

    assert first["run_id"] != second["run_id"]

    assert UUID(first["run_id"]).version == 4

    assert UUID(second["run_id"]).version == 4


def test_utc_timestamp():

    timestamp = datetime.fromisoformat(utc_now())

    assert timestamp.utcoffset().total_seconds() == 0


def test_execution_timestamps_and_duration():

    result = OrchestrationEngine([
        Task("first", noop),
    ]).run()

    started = datetime.fromisoformat(
        result["started_at_utc"]
    )

    finished = datetime.fromisoformat(
        result["finished_at_utc"]
    )

    assert finished >= started

    assert result["duration_seconds"] >= 0

    assert result["tasks"]["first"]["duration_seconds"] >= 0


def test_report_is_json_serializable():

    result = OrchestrationEngine([
        Task("first", noop),
    ]).run()

    recovered = json.loads(
        json.dumps(result, allow_nan=False)
    )

    assert recovered["execution_status"] == "completed"

    assert recovered["tasks"]["first"]["status"] == "success"


@pytest.mark.parametrize("action", [noop, fail])
def test_governance_is_always_no_go(action):

    result = OrchestrationEngine([
        Task("first", action),
    ]).run()

    assert result["deployment_approved"] is False

    assert result["deployment_decision"] == "NO-GO"

    assert result["automatic_retraining_allowed"] is False

    assert result["automatic_promotion_allowed"] is False

    assert result["human_review_required"] is True


def test_task_counts_are_consistent():

    result = OrchestrationEngine([
        Task("first", fail),
        Task("second", noop, ("first",)),
        Task("third", noop),
    ]).run()

    assert sum(
        result["task_counts"].values()
    ) == result["task_count"]

    assert result["task_count"] == 3

    assert result["task_counts"]["pending"] == 0


def test_engine_can_be_reused():

    executed = []

    engine = OrchestrationEngine([
        Task(
            "first",
            lambda: executed.append("first"),
        ),
    ])

    first = engine.run()
    second = engine.run()

    assert executed == ["first", "first"]

    assert first["task_counts"]["success"] == 1

    assert second["task_counts"]["success"] == 1


def test_keyboard_interrupt_is_not_swallowed():

    def interrupted():

        raise KeyboardInterrupt

    engine = OrchestrationEngine([
        Task("first", interrupted),
    ])

    with pytest.raises(KeyboardInterrupt):
        engine.run()
