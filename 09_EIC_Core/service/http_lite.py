"""Just enough HTTP/1.1 for three local processes to talk over kept-open connections."""
import asyncio
import json
from urllib.parse import parse_qsl, urlsplit


async def serve(handle, started):
    async def client(reader, writer):
        try:
            while line := await reader.readline():
                target = urlsplit(line.split()[1].decode())
                while (await reader.readline()).strip():
                    pass
                code, body = await handle(target.path, dict(parse_qsl(target.query)))
                raw = json.dumps(body).encode()
                writer.write(b"HTTP/1.1 %d X\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n%s"
                             % (code, len(raw), raw))
                await writer.drain()
        except (ConnectionError, asyncio.CancelledError):
            pass
        finally:
            writer.close()

    server = await asyncio.start_server(client, "127.0.0.1", 0)
    started(server.sockets[0].getsockname()[1])
    async with server:
        await server.serve_forever()


class Connection:
    """One kept-open client connection. `get` returns (status, body)."""

    def __init__(self, port):
        self.port, self.reader, self.writer = port, None, None

    async def get(self, path):
        if self.writer is None:
            self.reader, self.writer = await asyncio.open_connection("127.0.0.1", self.port)
        self.writer.write(f"GET {path} HTTP/1.1\r\nHost: local\r\n\r\n".encode())
        await self.writer.drain()
        line = await self.reader.readline()
        if not line:
            raise ConnectionError("closed")
        size = 0
        while (header := await self.reader.readline()).strip():
            key, _, value = header.partition(b":")
            if key.lower() == b"content-length":
                size = int(value)
        return int(line.split()[1]), json.loads(await self.reader.readexactly(size))

    def close(self):
        if self.writer is not None:
            self.writer.close()
        self.reader = self.writer = None
