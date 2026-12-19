---
id: BUG-0022
title: On Windows sima hangs in its first call (load_pre, load_example) because a tool loads a DLL while the server reads stdin
status: fixed
severity: high
component: server
found_in: 0.2.5
fixed_in: unreleased (after 0.2.5)
reported: 2026-12-19
reporter: David / Claude — the use test of atsw 2.2.0 (art-python atsw-suite/preflight/uso.py)
tags:
  - windows
  - mcp
  - stdio
references:
  - src/sima/session.py open_session (:105), the import of drvarma
  - src/sima/mcp_server.py main, _preload
  - drtran-python docs/BUGS.md BUG-91 (the same in mtram); janus-python bugs/BUG-0001
  - bugs/BUG-0022-repro/repro.py
---

## Summary

The tools import what they use when they are called: `load_pre` and
`load_example` reach `drvarma` (`session.open_session`), which imports
`scipy.stats`, and scipy loads the DLL of its BLAS (`scipy/linalg/blas.py`,
`_fblas`). On Windows a DLL loaded while the server is reading stdin from the
client's pipe waits forever, and the call never returns. Linux and macOS are
not affected.

## Impact

sima cannot be used on Windows with an MCP client (Claude Desktop, Claude
Code): its first tool never returns. Every version so far.

## Reproduction

The use test of atsw 2.2.0 from PyPI, on windows-latest with Python 3.10 and
3.14 (2026-12-19): `sima.load_pre` and `sima.load_example` passed the 400 s
limit; the server's stack (`faulthandler`) was in the load of `_fblas`, in the
main thread, inside the call. A minimal FastMCP server does the same with
nothing of the suite: importing `scipy.linalg` at the start it answers in
0.8 s, inside the tool it hangs.

The hang shows only on Windows; what prevents it is checked on any platform.
`python3 bugs/BUG-0022-repro/repro.py` (exits 1 while open) starts sima's
`main()` with `FastMCP.run` replaced by a check of `sys.modules`:

```
before  not loaded when the server starts reading stdin: scipy.linalg._fblas, scipy.stats, drvarma.ladder, drvarma.diagnostics, fue.cast_us, drvec
after   not loaded when the server starts reading stdin: none
```

## Root cause

Lazy imports in the tools, of modules that load a DLL, on a server that reads
stdin from a pipe in another thread. A child process that inherits that stdin
is exposed the same way: `viewer.py` and `jobs.py` (taskkill) passed no
`stdin` to `subprocess.run`.

## Fix

`mcp_server._preload()`, called in `main()` before `mcp.run()`: it imports
what the tools load when called (scipy, pandas, fue, drvarma and drvec with
their engines, matplotlib with Agg, pyfug, art), the optional ones only if
present. 1.8 s at the start. `stdin=subprocess.DEVNULL` in `viewer.py` and in
`jobs.py`'s taskkill. No number changes.

## Validation

`tests/test_bug0022_preload.py` runs the repro. On Windows, the use test of
the suite (`uso.py`) with this branch.
