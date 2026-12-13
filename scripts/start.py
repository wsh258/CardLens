"""Optional development command. The deployed service has no desktop dependency."""

from pathlib import Path
import subprocess
import os
import venv

root = Path(__file__).resolve().parent.parent
folder = root / ".venv"
python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if __name__ == "__main__":
    os.chdir(root)
    if not python.is_file():
        venv.create(folder, with_pip=True)

    def run(*args):
        subprocess.run([str(python), "-m", *args], check=True)

    run("pip", "install", "-r", "requirements.txt")
    run("scripts.init_db")
    run(
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "18761",
        "--no-access-log",
    )
