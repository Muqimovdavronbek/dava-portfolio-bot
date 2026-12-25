from __future__ import annotations

import asyncio
import logging


async def _handle_health_client(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    try:
        await asyncio.wait_for(reader.read(1024), timeout=5.0)
        body = b"OK\n"
        response = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/plain; charset=utf-8\r\n"
            + f"Content-Length: {len(body)}\r\n".encode("ascii")
            + b"Connection: close\r\n\r\n"
            + body
        )
        writer.write(response)
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass


async def start_health_server(port: int, host: str = "0.0.0.0") -> asyncio.AbstractServer:
    server = await asyncio.start_server(_handle_health_client, host=host, port=port)
    logging.info("Health check server listening on %s:%s", host, port)
    return server
