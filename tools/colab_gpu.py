"""Windows-to-WSL2 Debian bridge for official google-colab-cli (--auth=adc)."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

COLAB_BIN = "/root/.local/bin/colab"
WSL_DISTRO = "Debian"

GCLOUD_AUTH_INSTRUCTIONS = """Google Cloud Application Default Credentials (ADC) not found at:
  {adc_path}

Run these 2 commands in Windows PowerShell to authorize hamzaimranstudent@gmail.com:
  1) gcloud auth login hamzaimranstudent@gmail.com
  2) gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory
"""


def windows_to_wsl_path(path: str | Path) -> str:
    """Convert a Windows path (e.g., C:\\Users\\...) to a WSL2 /mnt/<drive>/... path."""
    raw = str(path).strip()
    if raw.startswith("/mnt/"):
        return raw
    m = re.match(r"^([A-Za-z]):[\\/](.*)$", raw)
    if not m:
        resolved = Path(raw).resolve()
        raw = str(resolved)
        m = re.match(r"^([A-Za-z]):[\\/](.*)$", raw)
    if not m:
        raise ValueError(f"Cannot convert path to WSL2 mount format: {path!r}")
    drive = m.group(1).lower()
    rest = m.group(2).replace("\\", "/")
    return f"/mnt/{drive}/{rest}"


def default_windows_adc_path() -> Path:
    """Return the standard Windows gcloud ADC JSON path."""
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) if appdata else (Path.home() / "AppData" / "Roaming")
    return base / "gcloud" / "application_default_credentials.json"


def build_wsl_colab_command(
    colab_args: list[str],
    adc_path: Path | None = None,
    colab_bin: str = COLAB_BIN,
    distro: str = WSL_DISTRO,
) -> list[str]:
    """Construct the wsl.exe invocation for google-colab-cli inside WSL2."""
    if adc_path is not None:
        wsl_adc = windows_to_wsl_path(adc_path)
        return [
            "wsl",
            "-d",
            distro,
            "--",
            "env",
            f"GOOGLE_APPLICATION_CREDENTIALS={wsl_adc}",
            colab_bin,
            "--auth=adc",
            *colab_args,
        ]
    return ["wsl", "-d", distro, "--", colab_bin, *colab_args]


def _build_colab_args(ns: argparse.Namespace) -> list[str]:
    cmd = ns.subcommand
    if cmd == "version":
        return ["version"]
    if cmd == "usage":
        return ["usage"]
    if cmd == "sessions":
        return ["sessions"]
    if cmd == "new":
        args = ["new", "-s", ns.name, "--gpu", ns.gpu]
        if ns.high_mem:
            args.append("--high-mem")
        return args
    if cmd == "stop":
        return ["stop", "-s", ns.name]
    if cmd == "run":
        args = ["run"]
        if ns.gpu:
            args.extend(["--gpu", ns.gpu])
        if ns.tpu:
            args.extend(["--tpu", ns.tpu])
        if ns.high_mem:
            args.append("--high-mem")
        if ns.keep:
            args.append("--keep")
        if ns.timeout is not None:
            args.extend(["--timeout", str(ns.timeout)])
        args.append(windows_to_wsl_path(ns.script_path))
        extra = list(ns.script_args or [])
        if extra and extra[0] == "--":
            extra = extra[1:]
        args.extend(extra)
        return args
    raise ValueError(f"Unsupported subcommand: {cmd}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RBA-Lab Windows-to-WSL2 Google Colab GPU bridge.")
    parser.add_argument("--dry-run", action="store_true", help="Print resolved WSL2 command JSON without executing.")
    parser.add_argument("--distro", default=WSL_DISTRO, help="WSL2 distribution name (default: Debian).")

    sub = parser.add_subparsers(dest="subcommand", required=True)
    sub.add_parser("version", help="Print installed google-colab-cli version in WSL2.")
    sub.add_parser("usage", help="Check Colab Compute Unit balance and burn rate.")
    sub.add_parser("sessions", help="List active Colab runtimes.")

    p_new = sub.add_parser("new", help="Provision a named persistent Colab GPU runtime.")
    p_new.add_argument("--name", required=True, help="Session name.")
    p_new.add_argument("--gpu", required=True, choices=["T4", "L4", "A100", "H100"], help="GPU type.")
    p_new.add_argument("--high-mem", action="store_true", help="Request high-RAM machine shape.")

    p_stop = sub.add_parser("stop", help="Terminate a named Colab runtime.")
    p_stop.add_argument("--name", required=True, help="Session name.")

    p_run = sub.add_parser("run", help="Run a local Python script on an ephemeral Colab runtime.")
    p_run.add_argument("script_path", help="Local Windows path to Python script.")
    p_run.add_argument("--gpu", choices=["T4", "L4", "A100", "H100"], default=None)
    p_run.add_argument("--tpu", choices=["v5e1", "v6e1"], default=None)
    p_run.add_argument("--high-mem", action="store_true")
    p_run.add_argument("--keep", action="store_true", help="Keep runtime alive after script completes.")
    p_run.add_argument("--timeout", type=float, default=300.0, help="Idle iopub timeout in seconds (default: 300.0).")
    p_run.add_argument("script_args", nargs="*", help="Optional script arguments (use -- before script flags).")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    ns = parser.parse_args(argv)
    colab_args = _build_colab_args(ns)

    adc_path = default_windows_adc_path()
    use_adc = ns.subcommand != "version"

    if use_adc and not ns.dry_run and not adc_path.exists():
        print(GCLOUD_AUTH_INSTRUCTIONS.format(adc_path=adc_path), file=sys.stderr)
        return 1

    cmd = build_wsl_colab_command(
        colab_args=colab_args,
        adc_path=adc_path if use_adc else None,
        distro=ns.distro,
    )

    if ns.dry_run:
        print(
            json.dumps(
                {
                    "status": "dry_run",
                    "subcommand": ns.subcommand,
                    "adc_path": str(adc_path) if use_adc else None,
                    "adc_exists": adc_path.exists() if use_adc else None,
                    "command": cmd,
                },
                indent=2,
            )
        )
        return 0

    proc = subprocess.run(cmd, text=True)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
