"""FastAPI application: routes, lifespan and websocket stream."""
import asyncio
import uuid
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect

from api.auth import verify_api_key
from api.metrics import get_system_metrics
from api.models import Server, ServerIn, ServerOut
from api.poller import poll_server, run_poll_loop

# server id -> Server
servers: dict[str, Server] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    poll_task = asyncio.create_task(run_poll_loop(servers))
    yield
    poll_task.cancel()
    try:
        await poll_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="DevOps Monitoring Dashboard API", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/metrics")
def metrics() -> dict:
    return get_system_metrics()


@app.websocket("/ws/metrics")
async def ws_metrics(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            await websocket.send_json(get_system_metrics())
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass


@app.post(
    "/servers",
    response_model=ServerOut,
    status_code=201,
    dependencies=[Depends(verify_api_key)],
)
def create_server(payload: ServerIn) -> Server:
    server_id = uuid.uuid4().hex[:8]
    server = Server(id=server_id, name=payload.name, host=payload.host, port=payload.port)
    servers[server_id] = server
    return server


@app.get("/servers", response_model=list[ServerOut])
def list_servers(status: Optional[str] = None) -> list[Server]:
    values = list(servers.values())
    if status:
        values = [s for s in values if s.status.lower() == status.lower()]
    return values


@app.get("/servers/{server_id}", response_model=ServerOut)
def get_server(server_id: str) -> Server:
    server = servers.get(server_id)
    if server is None:
        raise HTTPException(status_code=404, detail="Server not found")
    return server


@app.delete("/servers/{server_id}", status_code=204, dependencies=[Depends(verify_api_key)])
def delete_server(server_id: str) -> None:
    if server_id not in servers:
        raise HTTPException(status_code=404, detail="Server not found")
    del servers[server_id]


@app.post("/servers/{server_id}/check", response_model=ServerOut)
async def check_server(server_id: str) -> Server:
    server = servers.get(server_id)
    if server is None:
        raise HTTPException(status_code=404, detail="Server not found")
    await poll_server(server_id, server.base_url(), servers)
    return server
