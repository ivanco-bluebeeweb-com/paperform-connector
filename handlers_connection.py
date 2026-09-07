"""Connection handlers for Paperform."""
from __future__ import annotations
import uuid
from imperal_sdk import ActionResult
from app import chat
from schemas import NoParams, ConnectParams, ConnectionIdParams, ConnectionRecord, ConnectionList, DeleteResult
from paperform_client import PaperformClient

async def resolve_client(ctx, connection_id: str = "") -> PaperformClient:
    connections = (await ctx.store.get("connections", [])) or []
    if not connections:
        raise ValueError("No Paperform connection configured. Use connect_paperform first.")
    conn = None
    if connection_id:
        for c in connections:
            if c.get("id") == connection_id:
                conn = c
                break
        if not conn:
            raise ValueError(f"Connection {connection_id} not found.")
    else:
        conn = connections[0]
    return PaperformClient(api_key=conn["api_key"], base_url=conn.get("base_url", ""))

@chat.function("connect_paperform", "Connect Paperform account via API Access Token.", action_type="write", chain_callable=True, event="paperform-connector.connect_paperform", effects=["create:connection"], data_model=ConnectionRecord)
async def connect_paperform(ctx, params: ConnectParams) -> ActionResult:
    client = PaperformClient(api_key=params.api_key, base_url=params.base_url)
    res = await client.verify_auth()
    if res.get("status") == "error":
        return ActionResult.error(f"Failed to authenticate with Paperform: {res.get('error')}")
    connections = (await ctx.store.get("connections", [])) or []
    masked = params.api_key[:6] + "..." if len(params.api_key) > 6 else "***"
    record = {"id": f"conn_{uuid.uuid4().hex[:8]}", "label": params.label or "Primary Paperform", "api_key": params.api_key, "masked_key": masked, "base_url": params.base_url, "is_active": True}
    connections.append(record)
    await ctx.store.set("connections", connections)
    return ActionResult.success(record, summary=f"Connected Paperform account '{record['label']}'.")

@chat.function("list_connections", "List configured Paperform connections.", action_type="read", chain_callable=True, event="paperform-connector.list_connections", effects=["read:connections"], data_model=ConnectionList)
async def list_connections(ctx, params: NoParams) -> ActionResult:
    connections = (await ctx.store.get("connections", [])) or []
    safe = [{"id": c["id"], "label": c["label"], "masked_key": c["masked_key"], "base_url": c.get("base_url", ""), "is_active": c.get("is_active", True)} for c in connections]
    return ActionResult.success({"connections": safe, "total": len(safe)}, summary="Connections listed.")

@chat.function("disconnect_paperform", "Disconnect Paperform account and delete stored credentials.", action_type="destructive", chain_callable=True, event="paperform-connector.disconnect_paperform", effects=["delete:connection"], data_model=DeleteResult)
async def disconnect_paperform(ctx, params: ConnectionIdParams) -> ActionResult:
    connections = (await ctx.store.get("connections", [])) or []
    conns = [c for c in connections if c.get("id") != params.connection_id] if params.connection_id else []
    await ctx.store.set("connections", conns)
    return ActionResult.success({"success": True, "message": "Disconnected Paperform account."}, summary="Paperform disconnected.")
