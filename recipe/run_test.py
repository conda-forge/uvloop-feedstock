"""Smoke test for the uvloop package (runs on native and emulated platforms)."""

import asyncio
import sys
import sysconfig

import uvloop


async def handle(reader, writer):
    writer.write(await reader.read(100))
    await writer.drain()
    writer.close()


async def main():
    assert isinstance(asyncio.get_running_loop(), uvloop.Loop)

    # TCP echo over loopback exercises the libuv I/O path.
    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    writer.write(b"ping")
    assert await reader.read(100) == b"ping"
    writer.close()
    server.close()
    await server.wait_closed()


uvloop.run(main())

# The extension declares free-threading support: it must not re-enable the
# GIL on free-threaded builds.
if sysconfig.get_config_var("Py_GIL_DISABLED"):
    assert not sys._is_gil_enabled(), "uvloop re-enabled the GIL"

print("uvloop smoke test passed")
