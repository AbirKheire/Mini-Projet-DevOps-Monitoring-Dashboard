"""Background health checking of registered servers."""
import asyncio

import httpx

from api.models import Server


async def poll_server(server_id: str, url: str, store: dict[str, Server]) -> None:
    """Check one server's /health endpoint and update its status in the store.

    Status is set to:
      - "UP" if the server responds with HTTP 200
      - "DEGRADED" if it responds with any other status code
      - "DOWN" if the connection fails or times out
    """
    server = store.get(server_id)
    if server is None:
        return

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(f"{url}/health")
        server.status = "UP" if response.status_code == 200 else "DEGRADED"
    except httpx.RequestError:
        server.status = "DOWN"


async def run_poll_loop(store: dict[str, Server], interval: int = 10) -> None:
    """Poll every server in the store concurrently, forever.

    Meant to run as a background asyncio task started at app startup.
    """
    while True:
        tasks = [poll_server(server.id, server.base_url(), store) for server in store.values()]
        if tasks:
            await asyncio.gather(*tasks)
        await asyncio.sleep(interval)
