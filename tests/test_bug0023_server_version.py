"""BUG-0023: the server announces sima's version in `initialize`. On the
package that is imported (the wheel too); the repro,
bugs/BUG-0023-repro/repro.py, checks the same on src/."""
import asyncio

import pytest


def test_initialize_announces_simas_version():
    pytest.importorskip("mcp")
    import sima
    import sima.mcp_server as m
    from mcp.shared.memory import create_connected_server_and_client_session

    async def run():
        async with create_connected_server_and_client_session(m.mcp._mcp_server) as s:
            return await s.initialize()

    assert asyncio.run(run()).serverInfo.version == sima.__version__
