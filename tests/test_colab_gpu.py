"""Tests for the Windows-to-WSL2 Google Colab CLI GPU bridge."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.colab_gpu import build_wsl_colab_command, windows_to_wsl_path  # noqa: E402


def test_windows_to_wsl_path_conversion() -> None:
    assert windows_to_wsl_path(r"C:\Users\Hamza Imran\Desktop\script.py") == (
        "/mnt/c/Users/Hamza Imran/Desktop/script.py"
    )
    assert windows_to_wsl_path("d:/datasets/train.py") == "/mnt/d/datasets/train.py"


def test_build_wsl_colab_command_with_adc() -> None:
    adc = Path(r"C:\Users\Hamza Imran\AppData\Roaming\gcloud\application_default_credentials.json")
    cmd = build_wsl_colab_command(["run", "--gpu", "A100", "/mnt/c/work/train.py"], adc_path=adc)
    assert cmd[:4] == ["wsl", "-d", "Debian", "--"]
    expected_env = (
        "GOOGLE_APPLICATION_CREDENTIALS="
        "/mnt/c/Users/Hamza Imran/AppData/Roaming/gcloud/application_default_credentials.json"
    )
    assert expected_env in cmd
    assert "--auth=adc" in cmd
    assert cmd[-4:] == ["run", "--gpu", "A100", "/mnt/c/work/train.py"]


def test_colab_gpu_cli_dry_run_and_live_wsl_version() -> None:
    venv_py = REPO_ROOT / ".venv" / "Scripts" / "python.exe"

    dry = subprocess.run(
        [
            str(venv_py),
            str(REPO_ROOT / "tools" / "colab_gpu.py"),
            "--dry-run",
            "run",
            "experiments/train.py",
            "--gpu",
            "A100",
            "--timeout",
            "450",
        ],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert dry.returncode == 0
    payload = json.loads(dry.stdout)
    assert payload["status"] == "dry_run"
    assert "--auth=adc" in payload["command"]
    assert "--gpu" in payload["command"]
    assert "A100" in payload["command"]
    assert "--timeout" in payload["command"]
    assert "450.0" in payload["command"]

    ver = subprocess.run(
        [str(venv_py), str(REPO_ROOT / "tools" / "colab_gpu.py"), "version"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert ver.returncode == 0, f"WSL2 colab version failed: {ver.stderr}"
    assert len(ver.stdout.strip()) > 0
