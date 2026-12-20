---
id: BUG-0023
title: sima's MCP server announces the version of the mcp library, not its own
status: fixed
severity: low
component: server
found_in: 0.2.6
fixed_in: unreleased (after 0.2.6)
reported: 2026-12-19
reporter: the use test of atsw (art-python docs/ESTUDIO-prueba-de-uso.md §3, finding 1)
tags:
  - mcp
  - version
references:
  - src/sima/mcp_server.py (mcp = FastMCP(...))
  - mcp/server/lowlevel/server.py (create_initialization_options)
  - art-python BUG-0276, drtran-python BUG-92, janus-python BUG-0002 (the same)
---

## Summary

In the protocol's `initialize`, `serverInfo.version` is the version of the
`mcp` package (1.30.0), not sima-tseries's. A client that shows it says
"sima 1.30.0".

## Impact

Nothing breaks. It misleads whoever checks which sima is connected. The four
servers of the suite had it.

## Reproduction

    python3 bugs/BUG-0023-repro/repro.py   # exits 1 while open

## Root cause

`FastMCP(...)` takes no server version and builds its low-level server
without one; `create_initialization_options` then falls back on the version
of `mcp`.

## Fix

After `mcp` is built, `mcp._mcp_server.version = sima.__version__`.

## Validation

The repro exits 0; `tests/test_bug0023_server_version.py` checks it through
the `initialize` of an in-memory session.
