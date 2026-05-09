from __future__ import annotations

from pydantic import BaseModel, Field


class VerificationReport(BaseModel):
    commands_run: list[str] = Field(default_factory=list)
    passed: bool = False
    failures: list[str] = Field(default_factory=list)
    error_categories: list[str] = Field(default_factory=list)
    suggested_fixes: list[str] = Field(default_factory=list)
