from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"
PYTHON = str(ROOT / ".venv" / "Scripts" / "python.exe") if (ROOT / ".venv" / "Scripts" / "python.exe").exists() else sys.executable


def ensure_frontend_dependencies() -> None:
    node_modules = FRONTEND_DIR / "node_modules"
    package_json = FRONTEND_DIR / "package.json"

    if not package_json.exists():
        raise FileNotFoundError(f"Missing frontend package.json at {package_json}")

    if node_modules.exists():
        return

    npm = shutil.which("npm")
    if not npm:
        raise RuntimeError("npm is not available on PATH")

    print("Installing frontend dependencies...")
    subprocess.run([npm, "install"], cwd=FRONTEND_DIR, check=True)


def start_backend() -> subprocess.Popen:
    print("Starting backend on http://localhost:8000 ...")
    return subprocess.Popen(
        [PYTHON, "run.py"],
        cwd=BACKEND_DIR,
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )


def start_frontend() -> subprocess.Popen:
    npm = shutil.which("npm")
    if not npm:
        raise RuntimeError("npm is not available on PATH")

    print("Starting frontend on http://localhost:5173 ...")
    return subprocess.Popen(
        [npm, "run", "dev"],
        cwd=FRONTEND_DIR,
        env={**os.environ, "BROWSER": "none"},
    )


def main() -> int:
    ensure_frontend_dependencies()

    backend_process = start_backend()
    frontend_process = start_frontend()

    try:
        frontend_exit = frontend_process.wait()
        return frontend_exit
    except KeyboardInterrupt:
        print("Stopping project...")
        return 0
    finally:
        for process in (frontend_process, backend_process):
            if process and process.poll() is None:
                process.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
