"""Resumable cached GitHub + PyPI + OSV.dev harvester for Study 3 (Amendment 001)."""

from __future__ import annotations

import argparse
import ast
import asyncio
import base64
import configparser
import hashlib
import json
import math
import re
import subprocess
import time
import tomllib
from collections import deque
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import httpx
import networkx as nx
from packaging.markers import Marker
from packaging.requirements import InvalidRequirement, Requirement
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

STUDY_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = STUDY_DIR / "data" / "raw"
PROC_DIR = STUDY_DIR / "data" / "processed"
SNAPSHOT_UTC = datetime(2026, 11, 28, 20, 0, 0, tzinfo=UTC)

AI_DEPS = {
    "langchain",
    "langchain-core",
    "langchain-community",
    "langchain-openai",
    "langgraph",
    "llama-index",
    "llama-index-core",
    "llamaindex",
    "autogen",
    "pyautogen",
    "autogen-agentchat",
    "crewai",
    "openai",
    "anthropic",
    "mcp",
    "fastmcp",
    "pydantic-ai",
    "semantic-kernel",
    "haystack-ai",
    "farm-haystack",
    "dspy",
    "dspy-ai",
    "smolagents",
    "agno",
    "phidata",
    "litellm",
    "google-genai",
    "google-generativeai",
    "transformers",
    "vllm",
    "instructor",
}

AI_TEXT_RE = re.compile(
    r"\b(langchain|langgraph|llamaindex|llama-index|autogen|crewai|pydantic-ai|fastmcp|mcp|"
    r"ai[ -]?agent|llm[ -]?agent|multi[ -]?agent|agentic|openai|anthropic|rag|copilot)\b",
    re.IGNORECASE,
)

STAR_BINS = [
    ("50_250", "stars:50..250"),
    ("251_1000", "stars:251..1000"),
    ("1001_plus", "stars:>1000"),
]

MANIFEST_PATHS = [
    "pyproject.toml",
    "requirements.txt",
    "setup.cfg",
    "setup.py",
    "requirements/base.txt",
    "requirements/prod.txt",
    "python/pyproject.toml",
    "python/requirements.txt",
    "backend/pyproject.toml",
    "backend/requirements.txt",
    "src/pyproject.toml",
    "src/requirements.txt",
]
LOCKFILE_CANDIDATES = ["uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock", "requirements.lock"]


def norm_pkg(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.strip()).lower()


def _cache_read(path: Path) -> Any | None:
    if path.exists():
        try:
            txt = path.read_text(encoding="utf-8")
            if txt.strip():
                return json.loads(txt)
        except Exception:
            return None
    return None


def _cache_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    tmp.replace(path)


def _gh_api(endpoint: str, is_search: bool = False) -> Any:
    key = hashlib.sha256(endpoint.encode("utf-8")).hexdigest()[:24]
    sub = "gh_search" if is_search else "gh_rest"
    cpath = RAW_DIR / sub / f"{key}.json"
    cached = _cache_read(cpath)
    if cached is not None:
        return cached
    time.sleep(2.3 if is_search else 0.05)
    res = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        err = res.stderr.strip() or res.stdout.strip()
        if "404" in err or "Not Found" in err or "422" in err:
            payload = {"__error__": 404, "message": err}
            _cache_write(cpath, payload)
            return payload
        raise RuntimeError(f"gh api failed ({endpoint}): {err}")
    payload = json.loads(res.stdout)
    _cache_write(cpath, payload)
    return payload


def discover_candidates(cohort: str, per_bin: int) -> list[dict[str, Any]]:
    """Search contemporary (>=2021) GitHub Python repos stratified across star bins."""
    if cohort == "AI_AGENT":
        terms = ["langchain", "langgraph", "llamaindex", "crewai", "autogen", "mcp", '"ai agent"']
    else:
        terms = [
            "polars",
            "xarray",
            "scipy",
            "astropy",
            "biopython",
            "sympy",
            "statsmodels",
            "manim",
            "marimo",
            "bioinformatics",
            "geospatial",
            "rdkit",
            "networkx",
            "matplotlib",
        ]

    seen: dict[str, dict[str, Any]] = {}
    for bin_name, star_q in STAR_BINS:
        for term in terms:
            if sum(1 for r in seen.values() if r["star_bin"] == bin_name) >= per_bin:
                break
            q = f"{term} language:Python archived:false fork:false created:>=2021-01-01 pushed:>=2025-01-01 {star_q}"
            for page in (1, 2):
                ep = f"search/repositories?q={quote_plus(q)}&sort=stars&order=desc&per_page=50&page={page}"
                data = _gh_api(ep, is_search=True)
                items = data.get("items", []) if isinstance(data, dict) else []
                for item in items:
                    fn = item["full_name"]
                    if fn in seen:
                        continue
                    text_blob = " ".join([fn, item.get("description") or "", " ".join(item.get("topics") or [])])
                    if cohort == "SCI_PYTHON" and AI_TEXT_RE.search(text_blob):
                        continue
                    seen[fn] = {
                        "full_name": fn,
                        "stars": int(item["stargazers_count"]),
                        "created_at": item["created_at"],
                        "pushed_at": item["pushed_at"],
                        "description": (item.get("description") or "")[:240],
                        "topics": item.get("topics") or [],
                        "star_bin": bin_name,
                        "text_has_ai": bool(AI_TEXT_RE.search(text_blob)),
                    }
                if len(items) < 50:
                    break
                if sum(1 for r in seen.values() if r["star_bin"] == bin_name) >= per_bin:
                    break
    return list(seen.values())


def classify_specifier(spec_str: str) -> str:
    if not spec_str:
        return "unbounded"
    try:
        ss = SpecifierSet(spec_str)
    except InvalidSpecifier:
        return "unbounded"
    ops = [s.operator for s in ss]
    if not ops:
        return "unbounded"
    for s in ss:
        if s.operator == "==" and "*" not in s.version:
            return "exact_pin"
    if any(op in {"<", "<=", "~="} for op in ops):
        return "upper_bound"
    return "unbounded"


def _marker_matches_py312(marker: Marker) -> bool:
    if "extra" in str(marker):
        return False
    try:
        return bool(
            marker.evaluate(
                {
                    "python_version": "3.12",
                    "python_full_version": "3.12.0",
                    "sys_platform": "linux",
                    "platform_system": "Linux",
                    "os_name": "posix",
                    "implementation_name": "cpython",
                }
            )
        )
    except Exception:
        return True


def parse_req_line(raw_line: str) -> tuple[str, str, str] | None:
    line = raw_line.split("#", 1)[0].strip()
    if not line or line.startswith(("-", "--", "git+", "http://", "https://", ".", "/")):
        return None
    try:
        req = Requirement(line)
    except InvalidRequirement:
        return None
    if req.url:
        return None
    if req.marker and not _marker_matches_py312(req.marker):
        return None
    return (norm_pkg(req.name), str(req.specifier), classify_specifier(str(req.specifier)))


def _poetry_spec_to_pep440(val: Any) -> str:
    if isinstance(val, str):
        s = val.strip()
        if s == "*":
            return ""
        if s.startswith("^"):
            parts = s[1:].split(".")
            maj = int(parts[0]) if parts[0].isdigit() else 0
            return f">={s[1:]},<{maj + 1}.0.0"
        if s.startswith("~"):
            return f"~={s[1:]}"
        if s and s[0].isdigit():
            return f"=={s}"
        return s
    if isinstance(val, dict) and not val.get("optional", False):
        if "version" in val and isinstance(val["version"], str):
            return _poetry_spec_to_pep440(val["version"])
    return ""


def parse_manifest(filename: str, content: str) -> tuple[list[dict[str, str]], int, bool]:
    """Return (parsed_direct_deps, unparsed_count, has_build_system)."""
    deps: list[dict[str, str]] = []
    seen_pkgs: set[str] = set()
    unparsed = 0
    has_build_system = False

    if filename.endswith(".toml"):
        try:
            doc = tomllib.loads(content)
        except tomllib.TOMLDecodeError:
            return [], 1, False
        has_build_system = isinstance(doc.get("build-system"), dict)
        proj_deps = doc.get("project", {}).get("dependencies", [])
        if isinstance(proj_deps, list):
            for item in proj_deps:
                if not isinstance(item, str):
                    unparsed += 1
                    continue
                parsed = parse_req_line(item)
                if parsed is None:
                    unparsed += 1
                    continue
                pkg, spec, pcls = parsed
                if pkg not in seen_pkgs:
                    seen_pkgs.add(pkg)
                    deps.append({"name": pkg, "spec": spec, "pin_class": pcls})
        poetry_deps = doc.get("tool", {}).get("poetry", {}).get("dependencies", {})
        if isinstance(poetry_deps, dict) and not deps:
            for k, v in poetry_deps.items():
                nk = norm_pkg(k)
                if nk == "python" or nk in seen_pkgs:
                    continue
                if isinstance(v, dict) and v.get("optional", False):
                    continue
                spec = _poetry_spec_to_pep440(v)
                seen_pkgs.add(nk)
                deps.append({"name": nk, "spec": spec, "pin_class": classify_specifier(spec)})
    elif filename.endswith(".cfg"):
        cp = configparser.ConfigParser()
        try:
            cp.read_string(content)
        except Exception:
            return [], 1, True
        has_build_system = True
        raw_reqs = cp.get("options", "install_requires", fallback="")
        for raw in raw_reqs.splitlines():
            clean = raw.strip()
            if not clean:
                continue
            parsed = parse_req_line(clean)
            if parsed is None:
                unparsed += 1
                continue
            pkg, spec, pcls = parsed
            if pkg not in seen_pkgs:
                seen_pkgs.add(pkg)
                deps.append({"name": pkg, "spec": spec, "pin_class": pcls})
    elif filename.endswith("setup.py"):
        has_build_system = True
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    fname = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                    if fname == "setup":
                        for kw in node.keywords:
                            if kw.arg == "install_requires" and isinstance(kw.value, (ast.List, ast.Tuple)):
                                for elt in kw.value.elts:
                                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                                        parsed = parse_req_line(elt.value)
                                        if parsed is None:
                                            unparsed += 1
                                            continue
                                        pkg, spec, pcls = parsed
                                        if pkg not in seen_pkgs:
                                            seen_pkgs.add(pkg)
                                            deps.append({"name": pkg, "spec": spec, "pin_class": pcls})
        except Exception:
            return [], 1, True
    else:
        for raw in content.splitlines():
            clean = raw.split("#", 1)[0].strip()
            if not clean or clean.startswith(("-", "--")):
                continue
            parsed = parse_req_line(clean)
            if parsed is None:
                unparsed += 1
                continue
            pkg, spec, pcls = parsed
            if pkg not in seen_pkgs:
                seen_pkgs.add(pkg)
                deps.append({"name": pkg, "spec": spec, "pin_class": pcls})
    return deps, unparsed, has_build_system


def parse_lockfile(filename: str, content: str) -> dict[str, str]:
    pins: dict[str, str] = {}
    base = Path(filename).name
    if base in {"uv.lock", "poetry.lock", "pdm.lock"}:
        try:
            doc = tomllib.loads(content)
            for pkg in doc.get("package", []):
                if isinstance(pkg, dict) and "name" in pkg and "version" in pkg:
                    pins[norm_pkg(str(pkg["name"]))] = str(pkg["version"])
        except Exception:
            pass
    elif base == "Pipfile.lock":
        try:
            doc = json.loads(content)
            for section in ("default", "develop"):
                for k, v in (doc.get(section) or {}).items():
                    if isinstance(v, dict) and "version" in v:
                        pins[norm_pkg(k)] = str(v["version"]).lstrip("=")
        except Exception:
            pass
    elif base == "requirements.lock":
        for raw in content.splitlines():
            parsed = parse_req_line(raw)
            if parsed and parsed[2] == "exact_pin":
                pins[parsed[0]] = parsed[1].lstrip("=")
    return pins


def _decode_gh_blob(blob: Any) -> str | None:
    if isinstance(blob, dict) and blob.get("encoding") == "base64" and blob.get("content"):
        return base64.b64decode(blob["content"]).decode("utf-8", errors="replace")
    return None


def _parse_iso_day(s: str) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s[:10]).replace(tzinfo=UTC)
    except ValueError:
        return None


def fetch_repo_files(repo: dict[str, Any], parse_counters: dict[str, int] | None = None) -> dict[str, Any] | None:
    """Fetch root or 1-level subdir manifest, lockfile, commit dates, and >=90d t_old snapshot."""
    fn = repo["full_name"]
    tree = _gh_api(f"repos/{fn}/contents/")
    if not isinstance(tree, list):
        return None
    root_files = {item["name"] for item in tree if isinstance(item, dict) and item.get("type") == "file"}
    root_dirs = {item["name"] for item in tree if isinstance(item, dict) and item.get("type") == "dir"}

    candidate_paths: list[str] = []
    for p in ("pyproject.toml", "requirements.txt", "setup.cfg", "setup.py"):
        if p in root_files:
            candidate_paths.append(p)
    if "requirements" in root_dirs and not any(x.startswith("requirements") for x in candidate_paths):
        req_tree = _gh_api(f"repos/{fn}/contents/requirements")
        if isinstance(req_tree, list):
            rfiles = {it["name"] for it in req_tree if isinstance(it, dict) and it.get("type") == "file"}
            for p in ("base.txt", "prod.txt", "requirements.txt"):
                if p in rfiles:
                    candidate_paths.append(f"requirements/{p}")
    for sub in ("python", "backend", "src"):
        if sub in root_dirs and not candidate_paths:
            subtree = _gh_api(f"repos/{fn}/contents/{sub}")
            if isinstance(subtree, list):
                sfiles = {it["name"] for it in subtree if isinstance(it, dict) and it.get("type") == "file"}
                for p in ("pyproject.toml", "requirements.txt", "setup.cfg", "setup.py"):
                    if p in sfiles:
                        candidate_paths.append(f"{sub}/{p}")

    if parse_counters is not None and candidate_paths:
        parse_counters["eligible"] += 1

    manifest_path = None
    direct_deps: list[dict[str, str]] = []
    unparsed = 0
    has_build_system = False

    for cand in candidate_paths:
        txt = _decode_gh_blob(_gh_api(f"repos/{fn}/contents/{cand}"))
        if txt:
            deps, unp, hbs = parse_manifest(cand, txt)
            if deps:
                manifest_path = cand
                direct_deps = deps
                unparsed = unp
                has_build_system = hbs
                break

    if not manifest_path or not direct_deps:
        return None

    if parse_counters is not None:
        parse_counters["parsed"] += 1

    manifest_dir = str(Path(manifest_path).parent)
    lock_candidates = (
        LOCKFILE_CANDIDATES if manifest_dir == "." else [f"{manifest_dir}/{x}" for x in LOCKFILE_CANDIDATES]
    )
    check_dir_files = (
        root_files
        if manifest_dir == "."
        else {
            it["name"]
            for it in (_gh_api(f"repos/{fn}/contents/{manifest_dir}") or [])
            if isinstance(it, dict) and it.get("type") == "file"
        }
    )

    lockfile_path = None
    lock_pins: dict[str, str] = {}
    for lc in lock_candidates:
        if Path(lc).name in check_dir_files:
            txt = _decode_gh_blob(_gh_api(f"repos/{fn}/contents/{lc}"))
            if txt:
                parsed_pins = parse_lockfile(lc, txt)
                if parsed_pins:
                    lockfile_path = lc
                    lock_pins = parsed_pins
                    break

    commit_target = lockfile_path or manifest_path
    commits_raw = _gh_api(f"repos/{fn}/commits?path={commit_target}&per_page=40")
    commit_history: list[dict[str, str]] = []
    if isinstance(commits_raw, list):
        for c in commits_raw:
            sha = c.get("sha") or ""
            dt = (((c.get("commit") or {}).get("committer") or {}).get("date")) or ""
            if sha and dt:
                commit_history.append({"sha": sha, "date": dt[:10]})

    commit_dates = sorted({c["date"] for c in commit_history})
    last_dt = _parse_iso_day(commit_dates[-1]) if commit_dates else _parse_iso_day(repo["created_at"])
    staleness_days = max(0, (SNAPSHOT_UTC - (last_dt or SNAPSHOT_UTC)).days)

    # Fetch historical t_old (>= 90d before SNAPSHOT_UTC, oldest commit in history)
    t_old_date: str | None = None
    t_old_deps: list[dict[str, str]] = []
    t_old_pins: dict[str, str] = {}
    eligible_old = [c for c in commit_history if (d := _parse_iso_day(c["date"])) and (SNAPSHOT_UTC - d).days >= 90]
    if eligible_old:
        oldest = min(eligible_old, key=lambda c: c["date"])
        old_txt = _decode_gh_blob(_gh_api(f"repos/{fn}/contents/{commit_target}?ref={oldest['sha']}"))
        if old_txt:
            t_old_date = oldest["date"]
            if lockfile_path and commit_target == lockfile_path:
                t_old_pins = parse_lockfile(lockfile_path, old_txt)
            else:
                od, _, _ = parse_manifest(manifest_path, old_txt)
                t_old_deps = od

    return {
        **repo,
        "manifest_path": manifest_path,
        "is_application": not has_build_system,
        "direct_deps": direct_deps,
        "unparsed_lines": unparsed,
        "has_lockfile": lockfile_path is not None,
        "lockfile_path": lockfile_path,
        "lock_pins": lock_pins,
        "manifest_commit_dates": commit_dates,
        "manifest_staleness_days": staleness_days,
        "t_old_date": t_old_date,
        "t_old_deps": t_old_deps,
        "t_old_pins": t_old_pins,
    }


def match_cohorts(
    ai_pool: list[dict[str, Any]],
    sci_pool: list[dict[str, Any]],
    target_n: int,
    seed: int,
    max_log_star_diff: float = 0.25,
    max_age_diff_days: int = 365,
) -> list[dict[str, Any]]:
    """Hard-caliper 1-to-1 matching guaranteeing |log10_stars_diff| <= 0.25 & |age_diff| <= 365d."""
    import random

    rng = random.Random(seed)
    ai_shuf = list(ai_pool)
    rng.shuffle(ai_shuf)

    # Enumerate all caliper-feasible (score, ai_idx, sci_idx, ai_bin) pairs
    feasible: list[tuple[float, int, int, str]] = []
    for i, ai in enumerate(ai_shuf):
        ai_log = math.log10(max(ai["stars"], 1))
        ai_dt = _parse_iso_day(ai["created_at"]) or SNAPSHOT_UTC
        for j, sci in enumerate(sci_pool):
            sci_log = math.log10(max(sci["stars"], 1))
            sci_dt = _parse_iso_day(sci["created_at"]) or SNAPSHOT_UTC
            log_diff = abs(ai_log - sci_log)
            age_diff = abs((ai_dt - sci_dt).days)
            if log_diff <= max_log_star_diff and age_diff <= max_age_diff_days:
                bin_pen = 0.0 if ai["star_bin"] == sci["star_bin"] else 0.5
                score = bin_pen + log_diff + 0.35 * (age_diff / 365.25)
                feasible.append((score, i, j, ai["star_bin"]))

    feasible.sort(key=lambda t: t[0])

    # Phase 1: Equal allocation up to ceil(target_n / 3) per AI star bin
    per_bin_cap = math.ceil(target_n / len(STAR_BINS))
    used_ai: set[int] = set()
    used_sci: set[int] = set()
    bin_counts = {b: 0 for b, _ in STAR_BINS}
    chosen_pairs: list[tuple[int, int]] = []

    for _score, i, j, bname in feasible:
        if len(chosen_pairs) >= target_n:
            break
        if i in used_ai or j in used_sci or bin_counts[bname] >= per_bin_cap:
            continue
        used_ai.add(i)
        used_sci.add(j)
        bin_counts[bname] += 1
        chosen_pairs.append((i, j))

    # Phase 2: Fill remainder up to target_n from remaining feasible lowest-cost pairs
    for _score, i, j, _bname in feasible:
        if len(chosen_pairs) >= target_n:
            break
        if i in used_ai or j in used_sci:
            continue
        used_ai.add(i)
        used_sci.add(j)
        chosen_pairs.append((i, j))

    matched: list[dict[str, Any]] = []
    for pair_id, (i, j) in enumerate(chosen_pairs):
        matched.append({**ai_shuf[i], "cohort": "AI_AGENT", "match_pair_id": pair_id})
        matched.append({**sci_pool[j], "cohort": "SCI_PYTHON", "match_pair_id": pair_id})
    return matched


async def _fetch_pypi_one(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    pkg: str,
) -> tuple[str, dict[str, Any] | None]:
    cpath = RAW_DIR / "pypi_v2" / f"{pkg}.json"
    cached = _cache_read(cpath)
    if cached is not None:
        return pkg, None if cached.get("__missing__") else cached
    async with sem:
        try:
            resp = await client.get(f"https://pypi.org/pypi/{pkg}/json", timeout=15.0)
            if resp.status_code != 200:
                _cache_write(cpath, {"__missing__": True, "status": resp.status_code})
                return pkg, None
            raw = resp.json()
            releases_v2: dict[str, list[Any]] = {}
            for ver, files in (raw.get("releases") or {}).items():
                if not isinstance(files, list) or not files:
                    continue
                unyanked = any(not f.get("yanked", False) for f in files)
                dates = [str(f.get("upload_time_iso_8601") or f.get("upload_time") or "")[:10] for f in files]
                dates = [d for d in dates if d]
                releases_v2[ver] = [unyanked, min(dates) if dates else "2099-01-01"]
            slim = {
                "info": {
                    "name": (raw.get("info") or {}).get("name", pkg),
                    "version": (raw.get("info") or {}).get("version", ""),
                    "requires_dist": (raw.get("info") or {}).get("requires_dist") or [],
                },
                "releases_v2": releases_v2,
            }
            _cache_write(cpath, slim)
            return pkg, slim
        except Exception:
            return pkg, None


async def resolve_pypi_dag_pool(repos: list[dict[str, Any]]) -> dict[str, dict[str, Any] | None]:
    pypi_map: dict[str, dict[str, Any] | None] = {}
    frontier = sorted(
        {d["name"] for r in repos for d in r["direct_deps"]}
        | {d["name"] for r in repos for d in r.get("t_old_deps", [])}
        | {p for r in repos for p in r.get("t_old_pins", {})}
    )

    sem = asyncio.Semaphore(15)
    async with httpx.AsyncClient(headers={"User-Agent": "RBA-Lab-Study3/1.0"}) as client:
        for _hop in range(2):
            todo = [p for p in frontier if p not in pypi_map]
            if not todo:
                break
            results = await asyncio.gather(*[_fetch_pypi_one(client, sem, p) for p in todo])
            next_frontier: set[str] = set()
            for pkg, meta in results:
                pypi_map[pkg] = meta
                if meta:
                    for rd in (meta.get("info") or {}).get("requires_dist") or []:
                        parsed = parse_req_line(rd)
                        if parsed:
                            next_frontier.add(parsed[0])
            frontier = sorted(next_frontier)
    return pypi_map


def latest_allowed_version(
    meta: dict[str, Any] | None,
    spec_str: str,
    as_of_date: str | None = None,
) -> str | None:
    if not meta:
        return None
    releases_v2: dict[str, list[Any]] = meta.get("releases_v2") or {}
    fallback = str((meta.get("info") or {}).get("version") or "")
    try:
        ss = SpecifierSet(spec_str) if spec_str else SpecifierSet("")
    except InvalidSpecifier:
        return None if as_of_date else (fallback or None)
    allow_pre = bool(ss.prereleases)
    valid_vers: list[Version] = []
    for ver_str, info in releases_v2.items():
        has_unyanked, up_date = bool(info[0]), str(info[1])
        if not has_unyanked:
            continue
        if as_of_date and up_date > as_of_date:
            continue
        try:
            v = Version(ver_str)
        except InvalidVersion:
            continue
        if v.is_prerelease and not allow_pre:
            continue
        if ss.contains(v, prereleases=allow_pre):
            valid_vers.append(v)
    if valid_vers:
        return str(max(valid_vers))
    return None if as_of_date else (fallback or None)


def build_repo_dag(
    deps: list[dict[str, str]],
    lock_pins: dict[str, str],
    pypi_map: dict[str, dict[str, Any] | None],
    as_of_date: str | None = None,
) -> tuple[nx.DiGraph, dict[str, str], dict[str, str], int, int]:
    g = nx.DiGraph()
    root = "__ROOT__"
    g.add_node(root, depth=0)

    latest_versions: dict[str, str] = {}
    lock_versions: dict[str, str] = {}
    direct_attempted = 0
    direct_resolved = 0

    q: deque[tuple[str, int]] = deque()
    for d in deps:
        pkg = d["name"]
        direct_attempted += 1
        meta = pypi_map.get(pkg)
        if meta is not None:
            direct_resolved += 1
        ver = latest_allowed_version(meta, d["spec"], as_of_date=as_of_date)
        if ver:
            latest_versions[pkg] = ver
        if pkg in lock_pins:
            lock_versions[pkg] = lock_pins[pkg]
        elif ver:
            lock_versions[pkg] = ver
        g.add_node(pkg, depth=1)
        g.add_edge(root, pkg)
        q.append((pkg, 1))

    while q:
        pkg, depth = q.popleft()
        if depth >= 3:
            continue
        meta = pypi_map.get(pkg)
        if not meta:
            continue
        for rd in (meta.get("info") or {}).get("requires_dist") or []:
            parsed = parse_req_line(rd)
            if not parsed:
                continue
            child, spec, _ = parsed
            child_meta = pypi_map.get(child)
            if child not in g:
                g.add_node(child, depth=depth + 1)
                c_ver = latest_allowed_version(child_meta, spec, as_of_date=as_of_date)
                if c_ver:
                    latest_versions[child] = c_ver
                if child in lock_pins:
                    lock_versions[child] = lock_pins[child]
                elif c_ver:
                    lock_versions[child] = c_ver
                if depth + 1 < 3:
                    q.append((child, depth + 1))
            g.add_edge(pkg, child)

    return g, latest_versions, lock_versions, direct_attempted, direct_resolved


def _slim_vuln_v2(raw: dict[str, Any]) -> dict[str, Any]:
    vid = str(raw.get("id") or "")
    aliases = [str(a) for a in (raw.get("aliases") or [])]
    all_ids = [vid, *aliases]
    cves = sorted(x for x in all_ids if x.startswith("CVE-"))
    ghsas = sorted(x for x in all_ids if x.startswith("GHSA-"))
    canonical = cves[0] if cves else (ghsas[0] if ghsas else vid)

    db_sev = str((raw.get("database_specific") or {}).get("severity") or "").upper()
    is_hc = db_sev in {"HIGH", "CRITICAL"}
    for s in raw.get("severity") or []:
        score_str = str(s.get("score") or "")
        if score_str.replace(".", "", 1).isdigit() and float(score_str) >= 7.0:
            is_hc = True
    return {
        "id": vid,
        "canonical_id": canonical,
        "published": str(raw.get("published") or "")[:10],
        "is_high_crit": is_hc,
        "severity_label": db_sev or ("HIGH_CRIT" if is_hc else "MOD_LOW_UNK"),
    }


async def query_osv_versioned(
    pairs: set[tuple[str, str]],
) -> tuple[dict[tuple[str, str], list[str]], dict[str, dict[str, Any]]]:
    """Query OSV.dev versioned querybatch and fetch canonical alias-deduped vuln details."""
    pair_list = sorted(pairs)
    ver_cache = RAW_DIR / "osv" / "version_cache.json"
    cached_ver = _cache_read(ver_cache) or {}

    missing_pairs = [p for p in pair_list if f"{p[0]}=={p[1]}" not in cached_ver]
    async with httpx.AsyncClient(headers={"User-Agent": "RBA-Lab-Study3/1.0"}) as client:
        for i in range(0, len(missing_pairs), 500):
            chunk = missing_pairs[i : i + 500]
            payload = {
                "queries": [{"package": {"name": pkg, "ecosystem": "PyPI"}, "version": ver} for pkg, ver in chunk]
            }
            resp = await client.post("https://api.osv.dev/v1/querybatch", json=payload, timeout=30.0)
            resp.raise_for_status()
            for (pkg, ver), item in zip(chunk, resp.json().get("results", []), strict=True):
                cached_ver[f"{pkg}=={ver}"] = [v["id"] for v in item.get("vulns", [])]
        if missing_pairs:
            _cache_write(ver_cache, cached_ver)

        pair_vulns = {(pkg, ver): cached_ver.get(f"{pkg}=={ver}", []) for pkg, ver in pair_list}
        all_vids = sorted({vid for vids in pair_vulns.values() for vid in vids})
        vuln_details: dict[str, dict[str, Any]] = {}
        todo_vids: list[str] = []
        for vid in all_vids:
            vp = RAW_DIR / "osv" / "vulns_v2" / f"{vid}.json"
            c = _cache_read(vp)
            if c is not None:
                vuln_details[vid] = c
            else:
                todo_vids.append(vid)

        sem = asyncio.Semaphore(20)

        async def _fetch_v(vid: str) -> None:
            async with sem:
                try:
                    r = await client.get(f"https://api.osv.dev/v1/vulns/{vid}", timeout=15.0)
                    if r.status_code == 200:
                        slim = _slim_vuln_v2(r.json())
                        _cache_write(RAW_DIR / "osv" / "vulns_v2" / f"{vid}.json", slim)
                        vuln_details[vid] = slim
                except Exception:
                    pass

        if todo_vids:
            await asyncio.gather(*[_fetch_v(v) for v in todo_vids])

    return pair_vulns, vuln_details


def _count_canonical_cves(
    ver_map: dict[str, str],
    direct_names: set[str],
    trans_names: set[str],
    pair_vulns: dict[tuple[str, str], list[str]],
    vuln_details: dict[str, dict[str, Any]],
) -> tuple[set[str], set[str], int, dict[str, str]]:
    """Return deduplicated canonical CVE sets (direct, transitive, high_crit_count, {cid: pub_date})."""
    dir_cids: set[str] = set()
    tr_cids: set[str] = set()
    hc_cids: set[str] = set()
    cid_pub: dict[str, str] = {}

    for p, v in ver_map.items():
        for vid in pair_vulns.get((p, v), []):
            meta = vuln_details.get(vid) or {"canonical_id": vid, "published": "", "is_high_crit": False}
            cid = str(meta.get("canonical_id") or vid)
            pub = str(meta.get("published") or "")
            if cid not in cid_pub or (pub and (not cid_pub[cid] or pub < cid_pub[cid])):
                cid_pub[cid] = pub
            if p in direct_names:
                dir_cids.add(cid)
            elif p in trans_names:
                tr_cids.add(cid)
            if meta.get("is_high_crit"):
                hc_cids.add(cid)
    return dir_cids, tr_cids, len(hc_cids), cid_pub


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest and enrich Study 3 repo cohorts (Amendment 001).")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true", help="Run Midterm pilot (20 AI_AGENT vs 20 SCI_PYTHON)")
    mode.add_argument("--full", action="store_true", help="Run full sweep (120 AI_AGENT vs 120 SCI_PYTHON)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    PROC_DIR.mkdir(parents=True, exist_ok=True)
    target_n = 20 if args.pilot else 100
    per_bin_pool = 30 if args.pilot else 110

    ai_raw = discover_candidates("AI_AGENT", per_bin=per_bin_pool)
    sci_raw = discover_candidates("SCI_PYTHON", per_bin=int(per_bin_pool * 1.4))
    print(f"Discovered raw candidates: AI_AGENT={len(ai_raw)}, SCI_PYTHON={len(sci_raw)}")

    def _enrich_stratified(
        cands: list[dict[str, Any]],
        is_ai: bool,
        per_bin_cap: int,
    ) -> tuple[list[dict[str, Any]], dict[str, int]]:
        valid: list[dict[str, Any]] = []
        counters = {"attempted": 0, "eligible": 0, "parsed": 0}
        for bin_name, _ in STAR_BINS:
            bin_valid: list[dict[str, Any]] = []
            for c in cands:
                if c["star_bin"] != bin_name:
                    continue
                if len(bin_valid) >= per_bin_cap:
                    break
                counters["attempted"] += 1
                rec = fetch_repo_files(c, parse_counters=counters)
                if not rec:
                    continue
                dep_names = {d["name"] for d in rec["direct_deps"]}
                has_ai_dep = bool(dep_names & AI_DEPS)
                if is_ai and not (has_ai_dep or rec["text_has_ai"]):
                    continue
                if (not is_ai) and (has_ai_dep or rec["text_has_ai"]):
                    continue
                bin_valid.append(rec)
            valid.extend(bin_valid)
        return valid, counters

    ai_bin_cap = math.ceil(target_n * 1.6 / len(STAR_BINS))
    sci_bin_cap = math.ceil(target_n * 2.5 / len(STAR_BINS))
    ai_valid, ai_cnt = _enrich_stratified(ai_raw, is_ai=True, per_bin_cap=ai_bin_cap)
    sci_valid, sci_cnt = _enrich_stratified(sci_raw, is_ai=False, per_bin_cap=sci_bin_cap)
    print(
        f"Parsed manifests: AI {ai_cnt['parsed']}/{ai_cnt['eligible']} eligible "
        f"(of {ai_cnt['attempted']}), SCI {sci_cnt['parsed']}/{sci_cnt['eligible']} eligible "
        f"(of {sci_cnt['attempted']})"
    )

    matched = match_cohorts(ai_valid, sci_valid, target_n=target_n, seed=args.seed)
    n_ai = sum(r["cohort"] == "AI_AGENT" for r in matched)
    n_sci = sum(r["cohort"] == "SCI_PYTHON" for r in matched)
    print(f"Matched cohort size: {len(matched)} ({n_ai} AI vs {n_sci} SCI)")

    pypi_map = asyncio.run(resolve_pypi_dag_pool(matched))

    unique_pairs: set[tuple[str, str]] = set()
    built: list[dict[str, Any]] = []
    tot_dir_att = 0
    tot_dir_res = 0

    for rec in matched:
        dag, latest_vers, lock_vers, d_att, d_res = build_repo_dag(rec["direct_deps"], rec["lock_pins"], pypi_map)
        tot_dir_att += d_att
        tot_dir_res += d_res
        for p, v in list(latest_vers.items()) + list(lock_vers.items()):
            unique_pairs.add((p, v))

        # Historical t_old snapshot resolution (Amendment 001 Fix D)
        old_vers: dict[str, str] = {}
        old_direct: set[str] = set()
        old_trans: set[str] = set()
        if rec["t_old_date"]:
            if rec["t_old_pins"]:
                old_vers = dict(rec["t_old_pins"])
                old_direct = {d["name"] for d in rec["direct_deps"]}
                old_trans = set(old_vers) - old_direct
            elif rec["t_old_deps"]:
                odag, olat, _, _, _ = build_repo_dag(
                    rec["t_old_deps"],
                    {},
                    pypi_map,
                    as_of_date=rec["t_old_date"],
                )
                old_vers = olat
                old_direct = {d["name"] for d in rec["t_old_deps"]}
                old_trans = set(odag.nodes) - old_direct - {"__ROOT__"}
            for p, v in old_vers.items():
                unique_pairs.add((p, v))

        built.append(
            {
                "rec": rec,
                "dag": dag,
                "latest_vers": latest_vers,
                "lock_vers": lock_vers,
                "old_vers": old_vers,
                "old_direct": old_direct,
                "old_trans": old_trans,
            }
        )

    pair_vulns, vuln_details = asyncio.run(query_osv_versioned(unique_pairs))

    out_records: list[dict[str, Any]] = []
    for item in built:
        rec = item["rec"]
        dag = item["dag"]
        direct_names = {d["name"] for d in rec["direct_deps"]}
        trans_names = set(dag.nodes) - direct_names - {"__ROOT__"}
        n_dir = len(rec["direct_deps"])
        exact_n = sum(d["pin_class"] == "exact_pin" for d in rec["direct_deps"])
        upper_n = sum(d["pin_class"] == "upper_bound" for d in rec["direct_deps"])
        unbnd_n = sum(d["pin_class"] == "unbounded" for d in rec["direct_deps"])

        l_dir, l_tr, l_hc, l_pub = _count_canonical_cves(
            item["latest_vers"], direct_names, trans_names, pair_vulns, vuln_details
        )
        k_dir, k_tr, k_hc, k_pub = _count_canonical_cves(
            item["lock_vers"], direct_names, trans_names, pair_vulns, vuln_details
        )
        l_tot = l_dir | l_tr
        k_tot = k_dir | k_tr

        created_dt = _parse_iso_day(rec["created_at"]) or SNAPSHOT_UTC
        commit_dts = [d for s in rec["manifest_commit_dates"] if (d := _parse_iso_day(s)) is not None]
        active_cves = k_tot if rec["has_lockfile"] else l_tot
        active_pub = k_pub if rec["has_lockfile"] else l_pub

        unpatched_ages = [
            max(1, (SNAPSHOT_UTC - pub_dt).days)
            for cid in active_cves
            if (pub_dt := _parse_iso_day(active_pub.get(cid, ""))) is not None and pub_dt <= SNAPSHOT_UTC
        ]
        median_unpatched_age = float(sorted(unpatched_ages)[len(unpatched_ages) // 2]) if unpatched_ages else None

        # Ground-truth longitudinal remediation survival from t_old snapshot (>=90d before HEAD)
        survival_events: list[dict[str, Any]] = []
        placebo_events: list[dict[str, Any]] = []
        if rec["t_old_date"] and item["old_vers"]:
            t_old_dt = _parse_iso_day(rec["t_old_date"]) or created_dt
            o_dir, o_tr, _, o_pub = _count_canonical_cves(
                item["old_vers"], item["old_direct"], item["old_trans"], pair_vulns, vuln_details
            )
            for cid in sorted(o_dir | o_tr):
                pub_dt = _parse_iso_day(o_pub.get(cid, ""))
                if not pub_dt or pub_dt >= SNAPSHOT_UTC:
                    continue
                risk_start = max(pub_dt, t_old_dt)
                if cid in active_cves:
                    survival_events.append({"cid": cid, "event": 0, "days": max(1, (SNAPSHOT_UTC - risk_start).days)})
                else:
                    after = [c for c in commit_dts if c >= risk_start]
                    dur = max(1, (min(after) - risk_start).days) if after else 1
                    survival_events.append({"cid": cid, "event": 1, "days": dur})

                p_start = max(pub_dt - timedelta(days=180), t_old_dt)
                if cid in active_cves:
                    placebo_events.append({"cid": cid, "event": 0, "days": max(1, (SNAPSHOT_UTC - p_start).days)})
                else:
                    after_p = [c for c in commit_dts if c >= p_start]
                    dur_p = max(1, (min(after_p) - p_start).days) if after_p else 1
                    placebo_events.append({"cid": cid, "event": 1, "days": dur_p})

        depths = nx.get_node_attributes(dag, "depth")
        out_records.append(
            {
                "full_name": rec["full_name"],
                "cohort": rec["cohort"],
                "match_pair_id": rec["match_pair_id"],
                "star_bin": rec["star_bin"],
                "stars": rec["stars"],
                "log10_stars": round(math.log10(max(rec["stars"], 1)), 4),
                "created_at": rec["created_at"][:10],
                "repo_age_days": max(1, (SNAPSHOT_UTC - created_dt).days),
                "manifest_path": rec["manifest_path"],
                "is_application": rec["is_application"],
                "has_lockfile": rec["has_lockfile"],
                "lockfile_path": rec["lockfile_path"],
                "manifest_staleness_days": rec["manifest_staleness_days"],
                "t_old_date": rec["t_old_date"],
                "direct_dep_count": n_dir,
                "exact_pin_rate": exact_n / n_dir,
                "upper_bound_rate": upper_n / n_dir,
                "unbounded_rate": unbnd_n / n_dir,
                "total_dag_nodes": len(direct_names | trans_names),
                "total_dag_edges": dag.number_of_edges(),
                "max_dep_depth": max(depths.values()) if depths else 0,
                "direct_cve_count": len(l_dir),
                "transitive_cve_count": len(l_tr),
                "total_cve_count": len(l_tot),
                "has_any_cve": len(l_tot) > 0,
                "has_high_crit_cve": l_hc > 0,
                "transitive_vuln_share": (len(l_tr - l_dir) / len(l_tot)) if l_tot else 0.0,
                "lockfile_total_cve_count": len(k_tot),
                "lockfile_high_crit_count": k_hc,
                "active_cve_count": len(active_cves),
                "unpatched_cve_age_days": median_unpatched_age,
                "latest_cves": sorted(l_tot),
                "lockfile_cves": sorted(k_tot),
                "survival_events": survival_events,
                "placebo_events": placebo_events,
            }
        )

    out_name = "repos_pilot_v3.jsonl" if args.pilot else "repos_full.jsonl"
    out_path = PROC_DIR / out_name
    out_path.write_text("\n".join(json.dumps(r) for r in out_records) + "\n", encoding="utf-8")
    out_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()

    tot_elig = ai_cnt["eligible"] + sci_cnt["eligible"]
    tot_parsed = ai_cnt["parsed"] + sci_cnt["parsed"]
    tot_att = ai_cnt["attempted"] + sci_cnt["attempted"]
    manifest = {
        "mode": "pilot_v3" if args.pilot else "full",
        "snapshot_utc": SNAPSHOT_UTC.isoformat(),
        "seed": args.seed,
        "manifest_parse_stats": {
            "ai_attempted": ai_cnt["attempted"],
            "ai_eligible": ai_cnt["eligible"],
            "ai_parsed": ai_cnt["parsed"],
            "sci_attempted": sci_cnt["attempted"],
            "sci_eligible": sci_cnt["eligible"],
            "sci_parsed": sci_cnt["parsed"],
            "combined_raw_rate": tot_parsed / max(1, tot_att),
            "parse_success_among_eligible": tot_parsed / max(1, tot_elig),
        },
        "pypi_direct_resolution": {
            "attempted": tot_dir_att,
            "resolved": tot_dir_res,
            "rate": tot_dir_res / max(1, tot_dir_att),
        },
        "n_ai": sum(r["cohort"] == "AI_AGENT" for r in out_records),
        "n_sci": sum(r["cohort"] == "SCI_PYTHON" for r in out_records),
        "processed_file": str(out_path),
        "processed_sha256": out_sha,
    }
    mpath = STUDY_DIR / "data" / ("pilot_003_manifest.json" if args.pilot else "manifest.json")
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
