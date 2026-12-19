"""BUG-0022: what the tools load (a DLL) is loaded before sima reads stdin.
On the package that is imported (the wheel too): the repro,
bugs/BUG-0022-repro/repro.py, checks the same on src/."""
import json
import os
import subprocess
import sys

NEEDED = ["scipy.linalg._fblas", "scipy.stats", "drvarma.ladder", "drvarma.diagnostics",
          "fue.cast_us", "drvec"]
PROBE = f"""
import json, sys
sys.argv = ["sima"]
from mcp.server.fastmcp import FastMCP
def run(self, *a, **k):
    print(json.dumps([m for m in {NEEDED!r} if m not in sys.modules]))
FastMCP.run = run
from sima.mcp_server import main
main()
"""


def test_what_the_tools_load_is_loaded_when_stdin_is_read():
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p))
    r = subprocess.run([sys.executable, "-c", PROBE], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, timeout=300, env=env)
    assert r.returncode == 0, r.stderr[-2000:]
    assert json.loads(r.stdout.strip().splitlines()[-1]) == []
