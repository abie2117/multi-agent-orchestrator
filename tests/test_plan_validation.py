import pytest
from pydantic import ValidationError

from app.models.schemas import Plan


def test_plan_rejects_duplicate_task_ids():
    with pytest.raises(ValidationError):
        Plan.model_validate({
            "objective": "Prepare a response",
            "tasks": [
                {"id": "same", "specialist": "research", "instruction": "Find delivery facts"},
                {"id": "same", "specialist": "drafter", "instruction": "Draft a response"},
            ],
        })


def test_plan_rejects_empty_task_list():
    with pytest.raises(ValidationError):
        Plan.model_validate({"objective": "Prepare a response", "tasks": []})
