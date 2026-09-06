"""Pydantic schemas for Paperform Connector."""
from __future__ import annotations
from typing import Any, Optional, List, Dict
from pydantic import BaseModel, Field

class NoParams(BaseModel):
    pass

class ConnectParams(BaseModel):
    label: str = Field(default="", description="Friendly connection label.")
    api_key: str = Field(description="Paperform API Access Token.")
    base_url: str = Field(default="https://api.paperform.co/v1", description="Paperform API base URL.")

class ConnectionIdParams(BaseModel):
    connection_id: str = Field(default="", description="Connection identifier.")

class ConnectionRecord(BaseModel):
    id: str
    label: str
    masked_key: str
    base_url: str
    is_active: bool

class ConnectionList(BaseModel):
    connections: list[ConnectionRecord]
    total: int

class DeleteResult(BaseModel):
    success: bool
    message: str

class FormRecord(BaseModel):
    id: str
    title: str
    slug: Optional[str] = None
    created_at: Optional[str] = None
    submissions_count: int = 0
    raw: Dict[str, Any] = Field(default_factory=dict)

class FormList(BaseModel):
    forms: list[FormRecord]
    total: int

class ListFormsParams(BaseModel):
    connection_id: str = Field(default="", description="Optional connection ID.")
    limit: int = Field(default=20, ge=1, le=100)

class GetFormParams(BaseModel):
    connection_id: str = Field(default="", description="Optional connection ID.")
    form_id: str = Field(description="Paperform form ID or slug.")

class SubmissionRecord(BaseModel):
    id: str
    form_id: str
    created_at: Optional[str] = None
    data: Dict[str, Any] = Field(default_factory=dict)

class SubmissionList(BaseModel):
    submissions: list[SubmissionRecord]
    total: int

class ListSubmissionsParams(BaseModel):
    connection_id: str = Field(default="", description="Optional connection ID.")
    form_id: str = Field(description="Paperform form ID.")
    limit: int = Field(default=50, ge=1, le=100)

class AuditSurveyHealthResult(BaseModel):
    total_forms: int
    total_submissions: int
    status: str
    insights: list[str] = Field(default_factory=list)
