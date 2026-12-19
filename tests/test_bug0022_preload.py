"""BUG-0022: what the tools load (a DLL) is loaded before sima reads stdin."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def test_what_the_tools_load_is_loaded_when_stdin_is_read():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bugs", "BUG-0022-repro", "repro.py")],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
