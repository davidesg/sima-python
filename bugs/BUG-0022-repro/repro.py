"""BUG-0022: on Windows sima hangs in its first call, load_pre or
load_example. The tools import drvarma (and through it scipy) when they are
called, and a DLL loaded while the server reads stdin from the client's pipe
waits forever (the use test of atsw 2.2.0 on windows-latest, 2026-12-19;
the same as drtran BUG-91).

The hang shows only on Windows. What prevents it shows everywhere: that when
the server starts reading stdin, what the tools load is already loaded. This
starts sima's main() with FastMCP.run replaced by a check of sys.modules.

    python3 bugs/BUG-0022-repro/repro.py      Exits 1 while open.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "src")

# what load_pre / load_example and the figures load when they are called
NEEDED = ["scipy.linalg._fblas", "scipy.stats", "drvarma.ladder", "drvarma.diagnostics",
          "fue.cast_us", "drvec"]

PROBE = f"""
import json, sys
sys.path.insert(0, {SRC!r})
sys.argv = ["sima"]
from mcp.server.fastmcp import FastMCP
def run(self, *a, **k):
    print(json.dumps([m for m in {NEEDED!r} if m not in sys.modules]))
FastMCP.run = run
from sima.mcp_server import main
main()
"""
r = subprocess.run([sys.executable, "-c", PROBE], capture_output=True, text=True,
                   stdin=subprocess.DEVNULL, timeout=300)
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit(2)
missing = json.loads(r.stdout.strip().splitlines()[-1])
print("not loaded when the server starts reading stdin:", ", ".join(missing) or "none")
sys.exit(1 if missing else 0)
