"""Resumable cached GitHub + PyPI + OSV.dev harvester for Study 3 (AI/Agent vs. Scientific Python)."""

from __future__ import annotations

import argparse
import asyncio
import base64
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
    ("50_500", "stars:50..500"),
    ("501_5000", "stars:501..5000"),
    ("5001_plus", "stars:>5000"),
]

MANIFEST_CANDIDATES = ["pyproject.toml", "requirements.txt", "requirements/base.txt"]
LOCKFILE_CANDIDATES = ["uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock", "requirements.lock"]


def norm_pkg(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.strip()).lower()


def _cache_read(path: Path) -> Any | None:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def _cache_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def _gh_api(endpoint: str, is_search: bool = False) -> Any:
    key = hashlib.sha256(endpoint.encode("utf-8")).hexdigest()[:24]
    sub = "gh_search" if is_search else "gh_rest"
    cpath = RAW_DIR / sub / f"{key}.json"
    cached = _cache_read(cpath)
    if cached is not None:
        return cached
    if is_search:
        time.sleep(2.3)
    else:
        time.sleep(0.05)
    res = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        err = res.stderr.strip() or res.stdout.strip()
        if "404" in err or "Not Found" in err:
            payload = {"__error__": 404, "message": err}
            _cache_write(cpath, payload)
            return payload
        raise RuntimeError(f"gh api failed ({endpoint}): {err}")
    payload = json.loads(res.stdout)
    _cache_write(cpath, payload)
    return payload


def discover_candidates(cohort: str, per_bin: int) -> list[dict[str, Any]]:
    """Search GitHub Python repos across star strata with local caching."""
    if cohort == "AI_AGENT":
        terms = [
            "(langchain OR langgraph OR crewai OR autogen OR llamaindex OR pydantic-ai OR mcp)",
            '("ai agent" OR "llm agent" OR "multi-agent" OR agentic)',
        ]
    else:
        terms = [
            "(scipy OR astropy OR biopython OR sympy OR statsmodels OR scikit-image OR rdkit OR xarray)",
            "(matplotlib OR pandas OR networkx OR polars OR neuroimaging OR bioinformatics)",
        ]

    seen: dict[str, dict[str, Any]] = {}
    for bin_name, star_q in STAR_BINS:
        for term in terms:
            q = f"{term} language:Python archived:false fork:false pushed:>=2025-01-01 {star_q}"
            for page in (1, 2):
                from urllib.parse import quote_plus

                ep = f"search/repositories?q={quote_plus(q)}&sort=stars&order=desc&per_page=50&page={page}"
                data = _gh_api(ep, is_search=True)
                items = data.get("items", []) if isinstance(data, dict) else []
                for item in items:
                    fn = item["full_name"]
                    if fn in seen:
                        continue
                    text_blob = " ".join(
                        [
                            fn,
                            item.get("description") or "",
                            " ".join(item.get("topics") or []),
                        ]
                    )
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
    """Classify PEP 508 specifier string into exact_pin, upper_bound, or unbounded."""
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


def parse_req_line(raw_line: str) -> tuple[str, str, str] | None:
    """Parse one requirement string into (norm_name, spec_str, pin_class)."""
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


def _marker_matches_py312(marker: Marker) -> bool:
    """Evaluate PEP 508 marker safely excluding optional extras."""
    m_str = str(marker)
    if "extra" in m_str:
        return False
    try:
        env = {
            "python_version": "3.12",
            "python_full_version": "3.12.0",
            "sys_platform": "linux",
            "platform_system": "Linux",
            "os_name": "posix",
            "implementation_name": "cpython",
        }
        return bool(marker.evaluate(env))
    except Exception:
        return True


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
        if s[0].isdigit():
            return f"=={s}"
        return s
    if isinstance(val, dict) and not val.get("optional", False):
        if "version" in val and isinstance(val["version"], str):
            return _poetry_spec_to_pep440(val["version"])
    return ""


def parse_manifest(filename: str, content: str) -> tuple[list[dict[str, str]], int]:
    """Return (parsed_direct_deps, unparsed_count) from pyproject.toml or requirements.txt."""
    deps: list[dict[str, str]] = []
    seen_pkgs: set[str] = set()
    unparsed = 0

    if filename.endswith(".toml"):
        try:
            doc = tomllib.loads(content)
        except tomllib.TOMLDecodeError:
            return [], 1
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
    return deps, unparsed


def parse_lockfile(filename: str, content: str) -> dict[str, str]:
    """Extract {norm_pkg: pinned_version} from uv.lock, poetry.lock, pdm.lock, Pipfile.lock, or requirements.lock."""
    pins: dict[str, str] = {}
    if filename in {"uv.lock", "poetry.lock", "pdm.lock"}:
        try:
            doc = tomllib.loads(content)
            for pkg in doc.get("package", []):
                if isinstance(pkg, dict) and "name" in pkg and "version" in pkg:
                    pins[norm_pkg(str(pkg["name"]))] = str(pkg["version"])
        except Exception:
            pass
    elif filename == "Pipfile.lock":
        try:
            doc = json.loads(content)
            for section in ("default", "develop"):
                for k, v in (doc.get(section) or {}).items():
                    if isinstance(v, dict) and "version" in v:
                        pins[norm_pkg(k)] = str(v["version"]).lstrip("=")
        except Exception:
            pass
    elif filename == "requirements.lock":
        for raw in content.splitlines():
            parsed = parse_req_line(raw)
            if parsed and parsed[2] == "exact_pin":
                pins[parsed[0]] = parsed[1].lstrip("=")
    return pins


def fetch_repo_files(repo: dict[str, Any]) -> dict[str, Any] | None:
    """Fetch root manifest, optional lockfile, and commit timestamps via cached gh api."""
    fn = repo["full_name"]
    tree = _gh_api(f"repos/{fn}/contents/")
    if not isinstance(tree, list):
        return None
    files_by_name = {
        item["name"]: item["path"] for item in tree if isinstance(item, dict) and item.get("type") == "file"
    }

    manifest_path = None
    direct_deps: list[dict[str, str]] = []
    unparsed = 0

    for cand in ("pyproject.toml", "requirements.txt"):
        if cand in files_by_name:
            blob = _gh_api(f"repos/{fn}/contents/{cand}")
            if isinstance(blob, dict) and blob.get("encoding") == "base64":
                txt = base64.b64decode(blob["content"]).decode("utf-8", errors="replace")
                deps, unp = parse_manifest(cand, txt)
                if deps:
                    manifest_path = cand
                    direct_deps = deps
                    unparsed = unp
                    break

    if not manifest_path or not direct_deps:
        return None

    lockfile_path = None
    lock_pins: dict[str, str] = {}
    for lc in LOCKFILE_CANDIDATES:
        if lc in files_by_name:
            blob = _gh_api(f"repos/{fn}/contents/{lc}")
            if isinstance(blob, dict) and blob.get("encoding") == "base64":
                txt = base64.b64decode(blob["content"]).decode("utf-8", errors="replace")
                parsed_pins = parse_lockfile(lc, txt)
                if parsed_pins:
                    lockfile_path = lc
                    lock_pins = parsed_pins
                    break

    commit_target = lockfile_path or manifest_path
    commits_raw = _gh_api(f"repos/{fn}/commits?path={commit_target}&per_page=40")
    commit_dates = []
    if isinstance(commits_raw, list):
        for c in commits_raw:
            dt = (((c.get("commit") or {}).get("committer") or {}).get("date")) or ""
            if dt:
                commit_dates.append(dt)

    return {
        **repo,
        "manifest_path": manifest_path,
        "direct_deps": direct_deps,
        "unparsed_lines": unparsed,
        "has_lockfile": lockfile_path is not None,
        "lockfile_path": lockfile_path,
        "lock_pins": lock_pins,
        "manifest_commit_dates": sorted(set(commit_dates)),
    }


def match_cohorts(
    ai_pool: list[dict[str, Any]], sci_pool: list[dict[str, Any]], target_n: int, seed: int
) -> list[dict[str, Any]]:
    """Select balanced 1-to-1 matched AI_AGENT and SCI_PYTHON cohorts."""
    import random

    rng = random.Random(seed)
    ai_sorted = list(ai_pool)
    rng.shuffle(ai_sorted)

    # Spread proportionally across available strata
    selected_ai: list[dict[str, Any]] = []
    by_bin = {b: [r for r in ai_sorted if r["star_bin"] == b] for b, _ in STAR_BINS}
    while len(selected_ai) < target_n and any(by_bin.values()):
        for b, _ in STAR_BINS:
            if by_bin[b] and len(selected_ai) < target_n:
                selected_ai.append(by_bin[b].pop(0))

    unused_sci = list(sci_pool)
    matched: list[dict[str, Any]] = []
    for ai in selected_ai:
        if not unused_sci:
            break
        ai_log = math.log10(max(ai["stars"], 1))
        ai_yr = int(ai["created_at"][:4])
        best_idx = min(
            range(len(unused_sci)),
            key=lambda i: (
                (0.0 if unused_sci[i]["star_bin"] == ai["star_bin"] else 1.5)
                + abs(math.log10(max(unused_sci[i]["stars"], 1)) - ai_log)
                + 0.25 * abs(int(unused_sci[i]["created_at"][:4]) - ai_yr)
            ),
        )
        sci = unused_sci.pop(best_idx)
        ai_rec = {**ai, "cohort": "AI_AGENT", "match_pair_id": len(matched) // 2}
        sci_rec = {**sci, "cohort": "SCI_PYTHON", "match_pair_id": len(matched) // 2}
        matched.extend([ai_rec, sci_rec])
    return matched


async def _fetch_pypi_one(
    client: httpx.AsyncClient, sem: asyncio.Semaphore, pkg: str
) -> tuple[str, dict[str, Any] | None]:
    cpath = RAW_DIR / "pypi" / f"{pkg}.json"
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
            # Store slim PyPI metadata locally so cache stays fast and compact
            slim = {
                "info": {
                    "name": (raw.get("info") or {}).get("name", pkg),
                    "version": (raw.get("info") or {}).get("version", ""),
                    "requires_dist": (raw.get("info") or {}).get("requires_dist") or [],
                },
                "releases": {
                    ver: any(not f.get("yanked", False) for f in files)
                    for ver, files in (raw.get("releases") or {}).items()
                    if isinstance(files, list) and len(files) > 0
                },
            }
            _cache_write(cpath, slim)
            return pkg, slim
        except Exception:
            return pkg, None


async def resolve_pypi_dag_pool(repos: list[dict[str, Any]]) -> dict[str, dict[str, Any] | None]:
    """Resolve PyPI metadata for direct (hop-1) and transitive (hop-2) dependencies."""
    pypi_map: dict[str, dict[str, Any] | None] = {}
    frontier = sorted({d["name"] for r in repos for d in r["direct_deps"]})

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


def latest_allowed_version(meta: dict[str, Any] | None, spec_str: str) -> str | None:
    if not meta:
        return None
    releases: dict[str, bool] = meta.get("releases") or {}
    fallback = str((meta.get("info") or {}).get("version") or "")
    try:
        ss = SpecifierSet(spec_str) if spec_str else SpecifierSet("")
    except InvalidSpecifier:
        return fallback or None
    allow_pre = bool(ss.prereleases)
    valid_vers: list[Version] = []
    for ver_str, has_unyanked in releases.items():
        if not has_unyanked:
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
    return fallback or None


def build_repo_dag(
    repo: dict[str, Any],
    pypi_map: dict[str, dict[str, Any] | None],
) -> tuple[nx.DiGraph, dict[str, str], dict[str, str], int, int]:
    """Construct 2-hop NetworkX DAG and resolved {pkg: version} under latest-allowed & lockfile."""
    g = nx.DiGraph()
    root = "__ROOT__"
    g.add_node(root, depth=0)

    latest_versions: dict[str, str] = {}
    lock_versions: dict[str, str] = {}
    direct_attempted = 0
    direct_resolved = 0

    q: deque[tuple[str, int]] = deque()
    for d in repo["direct_deps"]:
        pkg = d["name"]
        direct_attempted += 1
        meta = pypi_map.get(pkg)
        if meta is not None:
            direct_resolved += 1
        ver = latest_allowed_version(meta, d["spec"])
        if ver:
            latest_versions[pkg] = ver
        if pkg in repo["lock_pins"]:
            lock_versions[pkg] = repo["lock_pins"][pkg]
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
                c_ver = latest_allowed_version(child_meta, spec)
                if c_ver:
                    latest_versions[child] = c_ver
                if child in repo["lock_pins"]:
                    lock_versions[child] = repo["lock_pins"][child]
                elif c_ver:
                    lock_versions[child] = c_ver
                if depth + 1 < 3:
                    q.append((child, depth + 1))
            g.add_edge(pkg, child)

    return g, latest_versions, lock_versions, direct_attempted, direct_resolved


async def query_osv_versions_and_vulns(
    pairs: set[tuple[str, str]],
    unique_pkgs: set[str],
) -> tuple[dict[tuple[str, str], list[str]], dict[str, list[str]], dict[str, dict[str, Any]]]:
    """Query OSV.dev querybatch for exact (pkg, ver) pairs and per-package advisory histories."""
    pair_list = sorted(pairs)
    pair_vulns: dict[tuple[str, str], list[str]] = {}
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

        for pkg, ver in pair_list:
            pair_vulns[(pkg, ver)] = cached_ver.get(f"{pkg}=={ver}", [])

        # Package-level advisory list for survival analysis (H1d)
        pkg_cache = RAW_DIR / "osv" / "pkg_vulns_cache.json"
        cached_pkg = _cache_read(pkg_cache) or {}
        missing_pkgs = sorted(p for p in unique_pkgs if p not in cached_pkg)
        for i in range(0, len(missing_pkgs), 500):
            chunk = missing_pkgs[i : i + 500]
            payload = {"queries": [{"package": {"name": pkg, "ecosystem": "PyPI"}} for pkg in chunk]}
            resp = await client.post("https://api.osv.dev/v1/querybatch", json=payload, timeout=30.0)
            resp.raise_for_status()
            for pkg, item in zip(chunk, resp.json().get("results", []), strict=True):
                cached_pkg[pkg] = [v["id"] for v in item.get("vulns", [])]
        if missing_pkgs:
            _cache_write(pkg_cache, cached_pkg)

        pkg_vulns = {p: cached_pkg.get(p, []) for p in unique_pkgs}

        # Fetch unique vulnerability details (cached individually)
        all_vids = sorted(
            {vid for vids in pair_vulns.values() for vid in vids} | {vid for vids in pkg_vulns.values() for vid in vids}
        )
        vuln_details: dict[str, dict[str, Any]] = {}
        todo_vids: list[str] = []
        for vid in all_vids:
            vp = RAW_DIR / "osv" / "vulns" / f"{vid}.json"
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
                        raw = r.json()
                        slim = _slim_vuln(raw)
                        _cache_write(RAW_DIR / "osv" / "vulns" / f"{vid}.json", slim)
                        vuln_details[vid] = slim
                except Exception:
                    pass

        if todo_vids:
            await asyncio.gather(*[_fetch_v(v) for v in todo_vids])

    return pair_vulns, pkg_vulns, vuln_details


def _slim_vuln(raw: dict[str, Any]) -> dict[str, Any]:
    db_sev = str((raw.get("database_specific") or {}).get("severity") or "").upper()
    is_hc = db_sev in {"HIGH", "CRITICAL"}
    for s in raw.get("severity") or []:
        score_str = str(s.get("score") or "")
        # Coarse check on CVSS v3/v4 vector numeric base or direct score
        if score_str.replace(".", "", 1).isdigit() and float(score_str) >= 7.0:
            is_hc = True
    return {
        "id": raw.get("id", ""),
        "published": str(raw.get("published") or "")[:10],
        "is_high_crit": is_hc,
        "severity_label": db_sev or ("HIGH_CRIT" if is_hc else "MOD_LOW_UNK"),
    }


def _parse_iso_day(s: str) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s[:10]).replace(tzinfo=UTC)
    except ValueError:
        return None


def _count_cves(
    ver_map: dict[str, str],
    direct_names: set[str],
    trans_names: set[str],
    pair_vulns: dict[tuple[str, str], list[str]],
    vuln_details: dict[str, dict[str, Any]],
) -> tuple[set[str], set[str], int]:
    dir_cves: set[str] = set()
    tr_cves: set[str] = set()
    hc_cves: set[str] = set()
    for p, v in ver_map.items():
        vids = pair_vulns.get((p, v), [])
        if p in direct_names:
            dir_cves.update(vids)
        elif p in trans_names:
            tr_cves.update(vids)
        for vid in vids:
            if (vuln_details.get(vid) or {}).get("is_high_crit"):
                hc_cves.add(vid)
    return dir_cves, tr_cves, len(hc_cves)


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest and enrich Study 3 repo cohorts.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true", help="Run Midterm pilot (20 AI_AGENT vs 20 SCI_PYTHON)")
    mode.add_argument("--full", action="store_true", help="Run full sweep (120 AI_AGENT vs 120 SCI_PYTHON)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    PROC_DIR.mkdir(parents=True, exist_ok=True)
    target_n = 20 if args.pilot else 120
    per_bin_pool = 18 if args.pilot else 80

    ai_raw = discover_candidates("AI_AGENT", per_bin=per_bin_pool)
    sci_raw = discover_candidates("SCI_PYTHON", per_bin=per_bin_pool * 2)
    print(f"Discovered raw candidates: AI_AGENT={len(ai_raw)}, SCI_PYTHON={len(sci_raw)}")

    def _enrich_pool(cands: list[dict[str, Any]], is_ai: bool, cap: int) -> tuple[list[dict[str, Any]], int, int]:
        valid: list[dict[str, Any]] = []
        attempted = 0
        for c in cands:
            if len(valid) >= cap:
                break
            attempted += 1
            rec = fetch_repo_files(c)
            if not rec:
                continue
            dep_names = {d["name"] for d in rec["direct_deps"]}
            has_ai_dep = bool(dep_names & AI_DEPS)
            if is_ai and not (has_ai_dep or rec["text_has_ai"]):
                continue
            if (not is_ai) and (has_ai_dep or rec["text_has_ai"]):
                continue
            valid.append(rec)
        return valid, attempted, len(valid)

    pool_cap = int(target_n * 1.45)
    ai_valid, ai_att, ai_ok = _enrich_pool(ai_raw, is_ai=True, cap=pool_cap)
    sci_valid, sci_att, sci_ok = _enrich_pool(sci_raw, is_ai=False, cap=int(target_n * 2.0))
    print(f"Parsed manifests: AI_AGENT {ai_ok}/{ai_att}, SCI_PYTHON {sci_ok}/{sci_att}")

    matched = match_cohorts(ai_valid, sci_valid, target_n=target_n, seed=args.seed)
    n_ai = sum(r["cohort"] == "AI_AGENT" for r in matched)
    n_sci = sum(r["cohort"] == "SCI_PYTHON" for r in matched)
    print(f"Matched cohort size: {len(matched)} ({n_ai} AI vs {n_sci} SCI)")

    pypi_map = asyncio.run(resolve_pypi_dag_pool(matched))

    unique_pairs: set[tuple[str, str]] = set()
    unique_pkgs: set[str] = set()
    built: list[dict[str, Any]] = []
    tot_dir_att = 0
    tot_dir_res = 0

    for rec in matched:
        dag, latest_vers, lock_vers, d_att, d_res = build_repo_dag(rec, pypi_map)
        tot_dir_att += d_att
        tot_dir_res += d_res
        for p, v in latest_vers.items():
            unique_pairs.add((p, v))
            unique_pkgs.add(p)
        for p, v in lock_vers.items():
            unique_pairs.add((p, v))
            unique_pkgs.add(p)
        built.append((rec, dag, latest_vers, lock_vers))

    pair_vulns, pkg_vulns, vuln_details = asyncio.run(query_osv_versions_and_vulns(unique_pairs, unique_pkgs))

    out_records: list[dict[str, Any]] = []
    for rec, dag, latest_vers, lock_vers in built:
        direct_names = {d["name"] for d in rec["direct_deps"]}
        trans_names = set(dag.nodes) - direct_names - {"__ROOT__"}
        n_dir = len(rec["direct_deps"])
        exact_n = sum(d["pin_class"] == "exact_pin" for d in rec["direct_deps"])
        upper_n = sum(d["pin_class"] == "upper_bound" for d in rec["direct_deps"])
        unbnd_n = sum(d["pin_class"] == "unbounded" for d in rec["direct_deps"])

        l_dir, l_tr, l_hc = _count_cves(latest_vers, direct_names, trans_names, pair_vulns, vuln_details)
        k_dir, k_tr, k_hc = _count_cves(lock_vers, direct_names, trans_names, pair_vulns, vuln_details)
        l_tot = l_dir | l_tr
        k_tot = k_dir | k_tr

        # Remediation survival pairs (post-creation OSV advisories across repo DAG)
        created_dt = _parse_iso_day(rec["created_at"]) or SNAPSHOT_UTC
        commit_dts = [d for s in rec["manifest_commit_dates"] if (d := _parse_iso_day(s)) is not None]
        active_cves = k_tot if rec["has_lockfile"] else l_tot

        survival_events: list[dict[str, Any]] = []
        placebo_events: list[dict[str, Any]] = []
        seen_vids: set[str] = set()
        for pkg in direct_names | trans_names:
            for vid in pkg_vulns.get(pkg, []):
                if vid in seen_vids:
                    continue
                seen_vids.add(vid)
                pub_str = (vuln_details.get(vid) or {}).get("published", "")
                pub_dt = _parse_iso_day(pub_str)
                if not pub_dt or pub_dt < created_dt or pub_dt >= SNAPSHOT_UTC:
                    continue
                still_vuln = vid in active_cves
                if still_vuln:
                    dur = max(1, (SNAPSHOT_UTC - pub_dt).days)
                    survival_events.append({"vid": vid, "event": 0, "days": dur})
                else:
                    after = [c for c in commit_dts if c >= pub_dt]
                    if after:
                        dur = max(1, (min(after) - pub_dt).days)
                        survival_events.append({"vid": vid, "event": 1, "days": dur})

                # NC-2b placebo date (-180d)
                p_pub = pub_dt - timedelta(days=180)
                if p_pub >= created_dt:
                    if still_vuln:
                        placebo_events.append({"vid": vid, "event": 0, "days": max(1, (SNAPSHOT_UTC - p_pub).days)})
                    else:
                        after_p = [c for c in commit_dts if c >= p_pub]
                        if after_p:
                            placebo_events.append({"vid": vid, "event": 1, "days": max(1, (min(after_p) - p_pub).days)})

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
                "has_lockfile": rec["has_lockfile"],
                "lockfile_path": rec["lockfile_path"],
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
                "latest_cves": sorted(l_tot),
                "lockfile_cves": sorted(k_tot),
                "survival_events": survival_events,
                "placebo_events": placebo_events,
            }
        )

    out_name = "repos_pilot.jsonl" if args.pilot else "repos_full.jsonl"
    out_path = PROC_DIR / out_name
    out_path.write_text("\n".join(json.dumps(r) for r in out_records) + "\n", encoding="utf-8")
    out_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()

    manifest = {
        "mode": "pilot" if args.pilot else "full",
        "snapshot_utc": SNAPSHOT_UTC.isoformat(),
        "seed": args.seed,
        "manifest_parse_stats": {
            "ai_attempted": ai_att,
            "ai_parsed": ai_ok,
            "sci_attempted": sci_att,
            "sci_parsed": sci_ok,
            "combined_parse_rate": (ai_ok + sci_ok) / max(1, ai_att + sci_att),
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
    mpath = STUDY_DIR / "data" / ("pilot_manifest.json" if args.pilot else "manifest.json")
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
