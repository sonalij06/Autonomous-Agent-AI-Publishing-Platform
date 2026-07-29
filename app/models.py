"""Pydantic models for API request/response."""
from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ExportFormat(str, Enum):
    markdown = "markdown"
    html = "html"
    json = "json"


class BlogRequest(BaseModel):
    topic: str = Field(..., min_length=5)
    audience: str = Field(default="general readers")
    tone: str = Field(default="conversational")
    export_format: ExportFormat = Field(default=ExportFormat.markdown)


class AgentStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


class AgentProgress(BaseModel):
    agent_name: str
    status: AgentStatus
    message: Optional[str] = None
    output_preview: Optional[str] = None


class BlogResponse(BaseModel):
    job_id: str
    topic: str
    status: str
    content: Optional[str] = None
    seo_metadata: Optional[dict] = None
    image_suggestions: Optional[dict] = None
    agent_progress: list[AgentProgress] = []
    export_urls: dict[str, str] = {}
    error: Optional[str] = None
