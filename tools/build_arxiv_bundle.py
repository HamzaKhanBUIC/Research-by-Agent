"""Build self-contained Overleaf / arXiv zip submission bundles from a study's paper/ directory."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


def _rewrite_figure_paths(tex_text: str, targets: list[str]) -> str:
    """Rewrite figure paths in main.tex so all images load from figures/<basename>."""
    updated = tex_text
    for target in targets:
        basename = Path(target).name
        updated = updated.replace(f"{{{target}}}", f"{{figures/{basename}}}")
    return updated


def build_bundle(study_dir: Path) -> dict[str, object]:
    """Validate citations, braces, and figures, then write paper/overleaf_arxiv_bundle.zip."""
    study_dir = study_dir.resolve()
    paper_dir = study_dir / "paper"
    tex_path = paper_dir / "main.tex"
    bib_path = paper_dir / "references.bib"

    if not tex_path.exists():
        raise FileNotFoundError(f"Missing LaTeX source: {tex_path}")
    if not bib_path.exists():
        raise FileNotFoundError(f"Missing BibTeX file: {bib_path}")

    tex_text = tex_path.read_text(encoding="utf-8")
    bib_text = bib_path.read_text(encoding="utf-8")

    brace_balance = tex_text.count("{") - tex_text.count("}")
    if brace_balance != 0:
        raise ValueError(f"Unbalanced braces in {tex_path}: balance={brace_balance}")

    bib_keys = set(re.findall(r"@\w+\{([^,]+),", bib_text))
    cited_keys = {k.strip() for grp in re.findall(r"\\cite\{([^}]+)\}", tex_text) for k in grp.split(",") if k.strip()}
    missing_cites = sorted(cited_keys - bib_keys)
    uncited_bib = sorted(bib_keys - cited_keys)
    if missing_cites:
        raise ValueError(f"Missing BibTeX entries for citations in {tex_path}: {missing_cites}")
    if uncited_bib:
        raise ValueError(f"Uncited BibTeX entries in {bib_path}: {uncited_bib}")

    fig_targets = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex_text)
    resolved_figs: list[tuple[str, Path]] = []
    missing_figs: list[str] = []
    seen_basenames: set[str] = set()
    for target in fig_targets:
        fig_path = (paper_dir / target).resolve()
        if not fig_path.exists():
            missing_figs.append(target)
            continue
        if fig_path.name not in seen_basenames:
            seen_basenames.add(fig_path.name)
            resolved_figs.append((fig_path.name, fig_path))
    if missing_figs:
        raise FileNotFoundError(f"Missing referenced figures in {paper_dir}: {missing_figs}")

    bundled_tex = _rewrite_figure_paths(tex_text, fig_targets)
    readme_txt = (
        "Overleaf / arXiv Submission Bundle (RBA-Lab)\n"
        f"Study: {study_dir.name}\n\n"
        "Compilation:\n"
        "1. Upload this zip archive directly to Overleaf (New Project -> Upload Project) or extract for arXiv.\n"
        "2. Compile with pdfLaTeX (`pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex`).\n"
        "3. All figures reside under figures/ matching rewritten \\includegraphics paths.\n"
    )

    bundle_path = paper_dir / "overleaf_arxiv_bundle.zip"
    with zipfile.ZipFile(bundle_path, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("main.tex", bundled_tex.encode("utf-8"))
        zf.writestr("references.bib", bib_text.encode("utf-8"))
        zf.writestr("README_OVERLEAF.txt", readme_txt.encode("utf-8"))
        for basename, fig_path in resolved_figs:
            zf.write(fig_path, arcname=f"figures/{basename}")

    bundle_sha = hashlib.sha256(bundle_path.read_bytes()).hexdigest()
    with zipfile.ZipFile(bundle_path, mode="r") as zf:
        namelist = zf.namelist()

    return {
        "study": study_dir.name,
        "bundle_path": str(bundle_path),
        "sha256": bundle_sha,
        "bib_keys_count": len(bib_keys),
        "missing_cites": missing_cites,
        "uncited_bib": uncited_bib,
        "missing_figs": missing_figs,
        "brace_balance": brace_balance,
        "files": namelist,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Package an RBA-Lab study paper/ into an Overleaf/arXiv zip bundle.")
    parser.add_argument("--study-dir", type=Path, required=True, help="Path to the study directory")
    args = parser.parse_args()
    result = build_bundle(args.study_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
