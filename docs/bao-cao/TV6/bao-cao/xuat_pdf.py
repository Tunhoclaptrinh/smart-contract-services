"""Print the report HTML to A4 with a local Chromium executable."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def browser():
    configured = os.environ.get("TV6_CHROME")
    if configured:
        return Path(configured)
    for name in ("chrome", "chromium", "chromium-browser", "msedge"):
        if executable := shutil.which(name):
            return Path(executable)
    workspace = Path(__file__).resolve().parents[2]
    cached = workspace / "btl-backend-audit/.data/browser-tools/chrome-headless-shell"
    if local := next(cached.rglob("chrome-headless-shell.exe"), None):
        return local
    for variable in ("ProgramFiles", "ProgramFiles(x86)"):
        base = os.environ.get(variable)
        if base:
            for relative in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                path = Path(base) / relative
                if path.is_file():
                    return path
    raise RuntimeError("Set TV6_CHROME to a local Chrome or Chromium executable.")


def export_pdf(html, destination):
    with TemporaryDirectory(prefix="tv6-chrome-") as profile:
        executable = browser()
        command = [str(executable), "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                   "--allow-file-access-from-files", f"--user-data-dir={profile}",
                   f"--print-to-pdf={destination}", html.resolve().as_uri()]
        if "headless_shell" in executable.stem or "headless-shell" in executable.stem:
            command.insert(1, "--no-sandbox")
        else:
            command.insert(1, "--headless=new")
        result = subprocess.run(command, capture_output=True, timeout=90)
        if result.returncode or not destination.is_file() or destination.stat().st_size < 5000:
            raise RuntimeError(result.stderr.decode(errors="replace"))


if __name__ == "__main__":
    source, output = map(Path, sys.argv[1:])
    export_pdf(source, output.resolve())
