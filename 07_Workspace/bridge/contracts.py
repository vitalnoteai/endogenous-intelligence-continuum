"""Shared, provider-neutral interface for calls from EIC and the workspace."""
from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field, JsonValue


class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Result(Inputs):
    summary: str = Field(min_length=1, max_length=8000)
    data: dict[str, JsonValue] = Field(default_factory=dict)
    sources: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


@dataclass(frozen=True)
class Skill:
    name: str
    title: str
    description: str
    capabilities: list[str]
    inputs: type[Inputs]
    run: Callable[[Inputs], Result]
    destination: str | None = None
    persistent: bool = False
    read_only: bool = False
