"""Internal data model + Pydantic schemas for the servers resource."""
from dataclasses import dataclass

from pydantic import BaseModel, Field


@dataclass
class Server:
    """Internal representation of a monitored server, kept in the in-memory store."""

    id: str
    name: str
    host: str
    port: int
    status: str = "unknown"

    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"


class ServerIn(BaseModel):
    """Payload accepted by POST /servers."""

    name: str
    host: str
    port: int = Field(..., ge=1, le=65535)


class ServerOut(BaseModel):
    """Payload returned to clients."""

    id: str
    name: str
    host: str
    port: int
    status: str
