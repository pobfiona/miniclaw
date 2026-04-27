from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class MiniHarnessModel(BaseModel):
    model_config = {"protected_namespaces": ()}


class ProjectCreate(MiniHarnessModel):
    name: str = Field(min_length=1, max_length=120)
    description: Optional[str] = None


class ModelConfigCreate(MiniHarnessModel):
    name: str = Field(min_length=1, max_length=120)
    provider: str = Field(default="openai-compatible", max_length=80)
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    api_key: Optional[str] = None
    temperature: float = 0.3
    max_tokens: int = 8192
    is_default: bool = False


class ModelConfigUpdate(MiniHarnessModel):
    name: Optional[str] = None
    provider: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    api_key: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    is_default: Optional[bool] = None


class SkillCreate(MiniHarnessModel):
    name: str = Field(min_length=1, max_length=120)
    display_name: Optional[str] = None
    source: str = "local"
    path: Optional[str] = None
    enabled: bool = True
    risk_level: str = "low"


class SkillUpdate(MiniHarnessModel):
    name: Optional[str] = None
    display_name: Optional[str] = None
    source: Optional[str] = None
    path: Optional[str] = None
    enabled: Optional[bool] = None
    risk_level: Optional[str] = None


class MemoryCreate(MiniHarnessModel):
    type: str = "project"
    title: str = Field(min_length=1, max_length=160)
    content: str = Field(min_length=1)
    tags: Optional[str] = None


class RunCreate(MiniHarnessModel):
    task: str = Field(min_length=1)
    model_config_id: Optional[str] = None
    skill_id: Optional[str] = None
