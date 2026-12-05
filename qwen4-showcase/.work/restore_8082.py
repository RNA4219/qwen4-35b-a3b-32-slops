"""Restore the original, user-authorized, temporarily paused local endpoint."""
import json
from pathlib import Path
import subprocess
import tempfile
import time
import urllib.request

work = Path(tempfile.gettempdir()) / "qwen4-showcase"
saved = json.loads((work/"restore-8082.json").read_text(encoding="utf-8-sig"))
port = saved["Port"]
url = f"http://127.0.0.1:{port}/v1/models"

def current_models():
    try:
        with urllib.request.urlopen(url,timeout=3) as response:
            return [element["id"] for element in json.load(response)["data"]]
    except (OSError, KeyError, ValueError):
        return []

existing = current_models()
if existing:
    if not any("3.8" in name for name in existing):
        raise SystemExit(f"8082 is already serving another model: {existing}")
    print(f"8082 already restored: {existing}")
    raise SystemExit(0)

exe = Path(saved["ExecutablePath"])
if exe.name.casefold() != "llama-server.exe" or port != 8082:
    raise SystemExit("Restoration record does not match the approved server")
with (work/"restore-8082-out.log").open("ab") as stdout, (work/"restore-8082-err.log").open("ab") as stderr:
    active = subprocess.Popen(saved["CommandLine"], executable=str(exe), cwd=str(exe.parent),
                              stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                              creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
for _ in range(90):
    if active.poll() is not None:
        raise SystemExit(f"8082 restoration exited: {active.returncode}")
    models = current_models()
    if any("3.8" in name for name in models):
        print(f"Restored existing 8082 server: {models}, pid={active.pid}")
        break
    time.sleep(2)
else:
    raise SystemExit("8082 restoration did not become ready in the observation window")
