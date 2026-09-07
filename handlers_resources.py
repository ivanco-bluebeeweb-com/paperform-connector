"""Resource handlers for Paperform."""
from __future__ import annotations
from imperal_sdk import ActionResult
from app import chat
from schemas import (
    ListFormsParams, FormList, FormRecord,
    GetFormParams,
    ListSubmissionsParams, SubmissionList, SubmissionRecord,
    ConnectionIdParams, AuditSurveyHealthResult
)
from handlers_connection import resolve_client

@chat.function("list_forms", "List forms in Paperform account.", action_type="read", chain_callable=True, event="paperform-connector.list_forms", effects=["read:forms"], data_model=FormList)
async def list_forms(params: ListFormsParams, ctx) -> ActionResult:
    client = await resolve_client(ctx, params.connection_id)
    items = await client.list_forms(limit=params.limit)
    res = [FormRecord(id=str(f.get("id", "")), title=f.get("title", "Untitled"), slug=f.get("slug"), created_at=f.get("created_at"), submissions_count=int(f.get("submissions", 0)), raw=f) for f in items]
    return ActionResult.success({"forms": [r.model_dump() for r in res], "total": len(res)}, summary="Forms listed.")

@chat.function("get_form", "Get details of a specific Paperform form.", action_type="read", chain_callable=True, event="paperform-connector.get_form", effects=["read:form"], data_model=FormRecord)
async def get_form(params: GetFormParams, ctx) -> ActionResult:
    client = await resolve_client(ctx, params.connection_id)
    f = await client.get_form(params.form_id)
    rec = FormRecord(id=str(f.get("id", params.form_id)), title=f.get("title", "Untitled"), slug=f.get("slug"), created_at=f.get("created_at"), submissions_count=int(f.get("submissions", 0)), raw=f)
    return ActionResult.success(rec.model_dump(), summary="Form retrieved.")

@chat.function("list_submissions", "List submissions for a Paperform form.", action_type="read", chain_callable=True, event="paperform-connector.list_submissions", effects=["read:submissions"], data_model=SubmissionList)
async def list_submissions(params: ListSubmissionsParams, ctx) -> ActionResult:
    client = await resolve_client(ctx, params.connection_id)
    items = await client.list_submissions(params.form_id, limit=params.limit)
    res = [SubmissionRecord(id=str(s.get("id", "")), form_id=params.form_id, created_at=s.get("created_at"), data=s.get("data", {})) for s in items]
    return ActionResult.success({"submissions": [r.model_dump() for r in res], "total": len(res)}, summary="Submissions listed.")

@chat.function("audit_survey_health", "Audit Paperform forms and submission activity.", action_type="read", chain_callable=True, event="paperform-connector.audit_survey_health", effects=["read:analytics"], data_model=AuditSurveyHealthResult)
async def audit_survey_health(params: ConnectionIdParams, ctx) -> ActionResult:
    client = await resolve_client(ctx, params.connection_id)
    forms = await client.list_forms(limit=20)
    total_subs = sum(int(f.get("submissions", 0)) for f in forms)
    insights = [f"Found {len(forms)} active forms with total {total_subs} submissions."]
    return ActionResult.success(AuditSurveyHealthResult(total_forms=len(forms), total_submissions=total_subs, status="HEALTHY" if forms else "EMPTY", insights=insights).model_dump(), summary=f"Audit completed: {len(forms)} forms.")
