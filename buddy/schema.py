"""Strict actions shared by the model adapter and the controller."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Report(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    requirement: str = Field(min_length=1, max_length=1000)
    test_status: Literal["passed", "failed", "tool_error"]
    test_excerpt: str = Field(min_length=1, max_length=3000)
    finding: str = Field(min_length=1, max_length=3000)
    next_step: str = Field(min_length=1, max_length=2000)
    limitation: str = Field(min_length=1, max_length=1500)


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["inspect_case", "run_checks", "final"]
    case_id: str = Field(min_length=1, max_length=50)
    reason: str = Field(min_length=1, max_length=300)
    report: Report | None = None
