"""Scaffold a new 4-layer ARA study directory from templates/study_template/."""

from __future__ import annotations

import argparse
import re
import shutil
from datetime import UTC, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = REPO_ROOT / "templates" / "study_template"


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    if not cleaned:
        raise ValueError(f"Invalid slug: {text!r}")
    return cleaned


def create_study(
    slug: str,
    title: str,
    domain: str,
    output_root: Path | None = None,
) -> Path:
    """Create a dated study folder populated from templates/study_template/."""
    safe_slug = slugify(slug)
    date_prefix = datetime.now(UTC).strftime("%Y-%m-%d")
    created_utc = datetime.now(UTC).isoformat()

    base_dir = output_root if output_root is not None else (REPO_ROOT / "studies")
    study_dir = base_dir / f"{date_prefix}_{safe_slug}"
    if study_dir.exists():
        raise FileExistsError(f"Study directory already exists: {study_dir}")

    shutil.copytree(TEMPLATE_DIR, study_dir)
    for sub in ("evidence/figures", "evidence/tables", "trace", "logs"):
        (study_dir / sub).mkdir(parents=True, exist_ok=True)

    replacements = {
        "{{TITLE}}": title.strip(),
        "{{SLUG}}": safe_slug,
        "{{DOMAIN}}": domain.strip(),
        "{{CREATED_UTC}}": created_utc,
    }
    for md_file in study_dir.glob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, value)
        md_file.write_text(content, encoding="utf-8")

    return study_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a new RBA-Lab study directory.")
    parser.add_argument("--slug", required=True, help="Short kebab-case slug for the study")
    parser.add_argument("--title", required=True, help="Full study title")
    parser.add_argument("--domain", required=True, help="Scientific domain")
    parser.add_argument("--output-root", type=Path, default=None, help="Optional override for studies/ root")
    args = parser.parse_args()

    study_path = create_study(
        slug=args.slug,
        title=args.title,
        domain=args.domain,
        output_root=args.output_root,
    )
    print(f"Created study: {study_path}")


if __name__ == "__main__":
    main()
