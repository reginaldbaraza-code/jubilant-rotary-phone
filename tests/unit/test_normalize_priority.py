"""
Lesson 1 — Unit tests for a single pure function.

Target: app.services.task_service.normalize_priority

Run only these tests:
    pytest tests/unit/test_normalize_priority.py -v

Run all unit tests:
    pytest -m unit
"""

import pytest

from app.services import task_service


# --- Happy path (one behavior, one assertion when possible) ---


@pytest.mark.unit
def test_normalize_priority_accepts_lowercase():
    assert task_service.normalize_priority("high") == "high"


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw, expected",
    [
        ("HIGH", "high"),           # case insensitive
        ("  medium  ", "medium"),   # strips whitespace
        ("Low", "low"),
    ],
    ids=["uppercase", "padded", "mixed-case"],
)
def test_normalize_priority_normalizes_input(raw, expected):
    """parametrize runs this test once per row — great for input variants."""
    assert task_service.normalize_priority(raw) == expected


@pytest.mark.unit
@pytest.mark.parametrize("priority", ["low", "medium", "high"])
def test_normalize_priority_accepts_all_valid_values(priority):
    assert task_service.normalize_priority(priority) == priority


# --- Failure path (exceptions) ---


@pytest.mark.unit
def test_normalize_priority_rejects_unknown_value():
    with pytest.raises(task_service.TaskValidationError) as exc_info:
        task_service.normalize_priority("urgent")

    # exc_info.value is the raised exception — useful for asserting the message
    assert "urgent" in str(exc_info.value)
    assert "low" in str(exc_info.value)


@pytest.mark.unit
@pytest.mark.parametrize("bad", ["", "   ", "critical", "HIGH!"])
def test_normalize_priority_rejects_invalid_inputs(bad):
    with pytest.raises(task_service.TaskValidationError):
        task_service.normalize_priority(bad)
