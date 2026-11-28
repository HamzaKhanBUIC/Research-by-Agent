"""Stage 1 Live-Verified Literature Triangulation for Study 3 (AI/Agent Python Supply-Chain CVE Audit).

Every BibTeX entry in paper/references.bib is grounded verbatim in live rba-lab-mcp
(Crossref / OpenAlex / arXiv) calls executed on 2026-11-28 with is_retracted=False.
"""

# ruff: noqa: E501

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402

VERIFIED_PAPERS = [
    {
        "source_id": "S3_LIT_01",
        "bib_key": "Alfadel2023empirical",
        "title": "Empirical analysis of security vulnerabilities in Python packages",
        "authors": ["Mahmoud Alfadel", "Diego Elias Costa", "Emad Shihab"],
        "year": 2023,
        "venue": "Empirical Software Engineering",
        "doi": "10.1007/s10664-022-10278-4",
        "url": "https://doi.org/10.1007/s10664-022-10278-4",
        "evidence_tier": "E1",
        "bibtex": """@article{Alfadel2023empirical,
  title = {Empirical analysis of security vulnerabilities in Python packages},
  author = {Mahmoud Alfadel and Diego Elias Costa and Emad Shihab},
  year = {2023},
  journal = {Empirical Software Engineering},
  doi = {10.1007/s10664-022-10278-4}
}""",
    },
    {
        "source_id": "S3_LIT_02",
        "bib_key": "Mahon2025pypitfall",
        "title": "PyPitfall: Dependency Chaos and Software Supply Chain Vulnerabilities in Python",
        "authors": ["Jacob Mahon", "Chenxi Hou", "Zhihao Yao"],
        "year": 2025,
        "venue": "arXiv preprint arXiv:2507.18075",
        "doi": "",
        "url": "http://arxiv.org/abs/2507.18075v1",
        "evidence_tier": "E2",
        "bibtex": """@article{Mahon2025pypitfall,
  title = {PyPitfall: Dependency Chaos and Software Supply Chain Vulnerabilities in Python},
  author = {Jacob Mahon and Chenxi Hou and Zhihao Yao},
  year = {2025},
  journal = {arXiv preprint arXiv:2507.18075},
  url = {https://arxiv.org/abs/2507.18075}
}""",
    },
    {
        "source_id": "S3_LIT_03",
        "bib_key": "Shafin2026patchrisk",
        "title": "PatchRisk: Forecasting Future Vulnerability Exposure in Open-Source Dependency Networks",
        "authors": ["Ashfaq Ali Shafin", "Khandaker Mamun Ahmed"],
        "year": 2026,
        "venue": "arXiv preprint arXiv:2609.13719",
        "doi": "",
        "url": "http://arxiv.org/abs/2609.13719v2",
        "evidence_tier": "E2",
        "bibtex": """@article{Shafin2026patchrisk,
  title = {PatchRisk: Forecasting Future Vulnerability Exposure in Open-Source Dependency Networks},
  author = {Ashfaq Ali Shafin and Khandaker Mamun Ahmed},
  year = {2026},
  journal = {arXiv preprint arXiv:2609.13719},
  url = {https://arxiv.org/abs/2609.13719}
}""",
    },
    {
        "source_id": "S3_LIT_04",
        "bib_key": "Hasan2026model",
        "title": "Model Context Protocol (MCP) at First Glance: Studying the Security and Maintainability of MCP Servers",
        "authors": [
            "Mohammed Mehedi Hasan",
            "Hao Li",
            "Emad Fallahzadeh",
            "Gopi Krishnan Rajbahadur",
            "Bram Adams",
            "Ahmed E. Hassan",
        ],
        "year": 2026,
        "venue": "ACM Transactions on Software Engineering and Methodology",
        "doi": "10.1145/3814959",
        "url": "https://doi.org/10.1145/3814959",
        "evidence_tier": "E1",
        "bibtex": """@article{Hasan2026model,
  title = {Model Context Protocol (MCP) at First Glance: Studying the Security and Maintainability of MCP Servers},
  author = {Mohammed Mehedi Hasan and Hao Li and Emad Fallahzadeh and Gopi Krishnan Rajbahadur and Bram Adams and Ahmed E. Hassan},
  year = {2026},
  journal = {ACM Transactions on Software Engineering and Methodology},
  doi = {10.1145/3814959}
}""",
    },
    {
        "source_id": "S3_LIT_05",
        "bib_key": "Decan2018on",
        "title": "On the impact of security vulnerabilities in the npm package dependency network",
        "authors": ["Alexandre Decan", "Tom Mens", "Eleni Constantinou"],
        "year": 2018,
        "venue": "Proceedings of the 15th International Conference on Mining Software Repositories",
        "doi": "10.1145/3196398.3196401",
        "url": "https://doi.org/10.1145/3196398.3196401",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Decan2018on,
  title = {On the impact of security vulnerabilities in the npm package dependency network},
  author = {Alexandre Decan and Tom Mens and Eleni Constantinou},
  year = {2018},
  booktitle = {Proceedings of the 15th International Conference on Mining Software Repositories},
  doi = {10.1145/3196398.3196401}
}""",
    },
    {
        "source_id": "S3_LIT_06",
        "bib_key": "Zerouali2022on",
        "title": "On the impact of security vulnerabilities in the npm and RubyGems dependency networks",
        "authors": ["Ahmed Zerouali", "Tom Mens", "Alexandre Decan", "Coen De Roover"],
        "year": 2022,
        "venue": "Empirical Software Engineering",
        "doi": "10.1007/s10664-022-10154-1",
        "url": "https://doi.org/10.1007/s10664-022-10154-1",
        "evidence_tier": "E1",
        "bibtex": """@article{Zerouali2022on,
  title = {On the impact of security vulnerabilities in the npm and RubyGems dependency networks},
  author = {Ahmed Zerouali and Tom Mens and Alexandre Decan and Coen De Roover},
  year = {2022},
  journal = {Empirical Software Engineering},
  doi = {10.1007/s10664-022-10154-1}
}""",
    },
    {
        "source_id": "S3_LIT_07",
        "bib_key": "Liu2022demystifying",
        "title": "Demystifying the vulnerability propagation and its evolution via dependency trees in the NPM ecosystem",
        "authors": ["Chengwei Liu", "Sen Chen", "Lingling Fan", "Bihuan Chen", "Yang Liu", "Xin Peng"],
        "year": 2022,
        "venue": "Proceedings of the 44th International Conference on Software Engineering",
        "doi": "10.1145/3510003.3510142",
        "url": "https://doi.org/10.1145/3510003.3510142",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Liu2022demystifying,
  title = {Demystifying the vulnerability propagation and its evolution via dependency trees in the NPM ecosystem},
  author = {Chengwei Liu and Sen Chen and Lingling Fan and Bihuan Chen and Yang Liu and Xin Peng},
  year = {2022},
  booktitle = {Proceedings of the 44th International Conference on Software Engineering},
  doi = {10.1145/3510003.3510142}
}""",
    },
    {
        "source_id": "S3_LIT_08",
        "bib_key": "Zahan2022what",
        "title": "What are weak links in the npm supply chain?",
        "authors": [
            "Nusrat Zahan",
            "Thomas Zimmermann",
            "Patrice Godefroid",
            "Brendan Murphy",
            "Chandra Maddila",
            "Laurie Williams",
        ],
        "year": 2022,
        "venue": "Proceedings of the 44th International Conference on Software Engineering: Software Engineering in Practice",
        "doi": "10.1145/3510457.3513044",
        "url": "https://doi.org/10.1145/3510457.3513044",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Zahan2022what,
  title = {What are weak links in the npm supply chain?},
  author = {Nusrat Zahan and Thomas Zimmermann and Patrice Godefroid and Brendan Murphy and Chandra Maddila and Laurie Williams},
  year = {2022},
  booktitle = {Proceedings of the 44th International Conference on Software Engineering: Software Engineering in Practice},
  doi = {10.1145/3510457.3513044}
}""",
    },
    {
        "source_id": "S3_LIT_09",
        "bib_key": "Ruohonen2021a",
        "title": "A Large-Scale Security-Oriented Static Analysis of Python Packages in PyPI",
        "authors": ["Jukka Ruohonen", "Kalle Hjerppe", "Kalle Rindell"],
        "year": 2021,
        "venue": "2021 18th International Conference on Privacy, Security and Trust (PST)",
        "doi": "10.1109/pst52912.2021.9647791",
        "url": "https://doi.org/10.1109/pst52912.2021.9647791",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Ruohonen2021a,
  title = {A Large-Scale Security-Oriented Static Analysis of Python Packages in PyPI},
  author = {Jukka Ruohonen and Kalle Hjerppe and Kalle Rindell},
  year = {2021},
  booktitle = {2021 18th International Conference on Privacy, Security and Trust (PST)},
  doi = {10.1109/pst52912.2021.9647791}
}""",
    },
    {
        "source_id": "S3_LIT_10",
        "bib_key": "Guo2023an",
        "title": "An Empirical Study of Malicious Code In PyPI Ecosystem",
        "authors": ["Wenbo Guo", "Zhengzi Xu", "Chengwei Liu", "Cheng Huang", "Yong Fang", "Yang Liu"],
        "year": 2023,
        "venue": "2023 38th IEEE/ACM International Conference on Automated Software Engineering (ASE)",
        "doi": "10.1109/ase56229.2023.00135",
        "url": "https://doi.org/10.1109/ase56229.2023.00135",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Guo2023an,
  title = {An Empirical Study of Malicious Code In PyPI Ecosystem},
  author = {Wenbo Guo and Zhengzi Xu and Chengwei Liu and Cheng Huang and Yong Fang and Yang Liu},
  year = {2023},
  booktitle = {2023 38th IEEE/ACM International Conference on Automated Software Engineering (ASE)},
  doi = {10.1109/ase56229.2023.00135}
}""",
    },
    {
        "source_id": "S3_LIT_11",
        "bib_key": "Wang2020watchman",
        "title": "Watchman: monitoring dependency conflicts for Python library ecosystem",
        "authors": [
            "Ying Wang",
            "Ming Wen",
            "Yepang Liu",
            "Yibo Wang",
            "Zhenming Li",
            "Chao Wang",
            "Hai Yu",
            "Shing-Chi Cheung",
            "Chang Xu",
            "Zhiliang Zhu",
        ],
        "year": 2020,
        "venue": "Proceedings of the ACM/IEEE 42nd International Conference on Software Engineering",
        "doi": "10.1145/3377811.3380426",
        "url": "https://doi.org/10.1145/3377811.3380426",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Wang2020watchman,
  title = {Watchman: monitoring dependency conflicts for Python library ecosystem},
  author = {Ying Wang and Ming Wen and Yepang Liu and Yibo Wang and Zhenming Li and Chao Wang and Hai Yu and Shing-Chi Cheung and Chang Xu and Zhiliang Zhu},
  year = {2020},
  booktitle = {Proceedings of the ACM/IEEE 42nd International Conference on Software Engineering},
  doi = {10.1145/3377811.3380426}
}""",
    },
    {
        "source_id": "S3_LIT_12",
        "bib_key": "Latendresse2022not",
        "title": "Not All Dependencies are Equal: An Empirical Study on Production Dependencies in NPM",
        "authors": ["Jasmine Latendresse", "Suhaib Mujahid", "Diego Elias Costa", "Emad Shihab"],
        "year": 2022,
        "venue": "Proceedings of the 37th IEEE/ACM International Conference on Automated Software Engineering",
        "doi": "10.1145/3551349.3556896",
        "url": "https://doi.org/10.1145/3551349.3556896",
        "evidence_tier": "E1",
        "bibtex": """@inproceedings{Latendresse2022not,
  title = {Not All Dependencies are Equal: An Empirical Study on Production Dependencies in NPM},
  author = {Jasmine Latendresse and Suhaib Mujahid and Diego Elias Costa and Emad Shihab},
  year = {2022},
  booktitle = {Proceedings of the 37th IEEE/ACM International Conference on Automated Software Engineering},
  doi = {10.1145/3551349.3556896}
}""",
    },
    {
        "source_id": "S3_LIT_13",
        "bib_key": "Gao2024pyradar",
        "title": "PyRadar: Towards Automatically Retrieving and Validating Source Code Repository Information for PyPI Packages",
        "authors": ["Kai Gao", "Weiwei Xu", "Wenhao Yang", "Minghui Zhou"],
        "year": 2024,
        "venue": "Proceedings of the ACM on Software Engineering",
        "doi": "10.1145/3660822",
        "url": "https://doi.org/10.1145/3660822",
        "evidence_tier": "E1",
        "bibtex": """@article{Gao2024pyradar,
  title = {PyRadar: Towards Automatically Retrieving and Validating Source Code Repository Information for PyPI Packages},
  author = {Kai Gao and Weiwei Xu and Wenhao Yang and Minghui Zhou},
  year = {2024},
  journal = {Proceedings of the ACM on Software Engineering},
  doi = {10.1145/3660822}
}""",
    },
    {
        "source_id": "S3_LIT_14",
        "bib_key": "Zhang2025killing",
        "title": "Killing Two Birds with One Stone: Malicious Package Detection in NPM and PyPI using a Single Model of Malicious Behavior Sequence",
        "authors": [
            "Junan Zhang",
            "Kaifeng Huang",
            "Yiheng Huang",
            "Bihuan Chen",
            "Ruisi Wang",
            "Chong Wang",
            "Xin Peng",
        ],
        "year": 2025,
        "venue": "ACM Transactions on Software Engineering and Methodology",
        "doi": "10.1145/3705304",
        "url": "https://doi.org/10.1145/3705304",
        "evidence_tier": "E1",
        "bibtex": """@article{Zhang2025killing,
  title = {Killing Two Birds with One Stone: Malicious Package Detection in NPM and PyPI using a Single Model of Malicious Behavior Sequence},
  author = {Junan Zhang and Kaifeng Huang and Yiheng Huang and Bihuan Chen and Ruisi Wang and Chong Wang and Xin Peng},
  year = {2025},
  journal = {ACM Transactions on Software Engineering and Methodology},
  doi = {10.1145/3705304}
}""",
    },
    {
        "source_id": "S3_LIT_15",
        "bib_key": "Okafor2024sok",
        "title": "SoK: Analysis of Software Supply Chain Security by Establishing Secure Design Properties",
        "authors": ["Chinenye Okafor", "Taylor R. Schorlemmer", "Santiago Torres-Arias", "James C. Davis"],
        "year": 2024,
        "venue": "arXiv preprint arXiv:2406.10109",
        "doi": "",
        "url": "http://arxiv.org/abs/2406.10109v1",
        "evidence_tier": "E2",
        "bibtex": """@article{Okafor2024sok,
  title = {SoK: Analysis of Software Supply Chain Security by Establishing Secure Design Properties},
  author = {Chinenye Okafor and Taylor R. Schorlemmer and Santiago Torres-Arias and James C. Davis},
  year = {2024},
  journal = {arXiv preprint arXiv:2406.10109},
  url = {https://arxiv.org/abs/2406.10109}
}""",
    },
    {
        "source_id": "S3_LIT_16",
        "bib_key": "Kaplan1958nonparametric",
        "title": "Nonparametric Estimation from Incomplete Observations",
        "authors": ["E. L. Kaplan", "Paul Meier"],
        "year": 1958,
        "venue": "Journal of the American Statistical Association",
        "doi": "10.1080/01621459.1958.10501452",
        "url": "https://doi.org/10.1080/01621459.1958.10501452",
        "evidence_tier": "E1",
        "bibtex": """@article{Kaplan1958nonparametric,
  title = {Nonparametric Estimation from Incomplete Observations},
  author = {E. L. Kaplan and Paul Meier},
  year = {1958},
  journal = {Journal of the American Statistical Association},
  doi = {10.1080/01621459.1958.10501452}
}""",
    },
    {
        "source_id": "S3_LIT_17",
        "bib_key": "Benjamini1995controlling",
        "title": "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing",
        "authors": ["Yoav Benjamini", "Yosef Hochberg"],
        "year": 1995,
        "venue": "Journal of the Royal Statistical Society Series B: Statistical Methodology",
        "doi": "10.1111/j.2517-6161.1995.tb02031.x",
        "url": "https://doi.org/10.1111/j.2517-6161.1995.tb02031.x",
        "evidence_tier": "E1",
        "bibtex": """@article{Benjamini1995controlling,
  title = {Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing},
  author = {Yoav Benjamini and Yosef Hochberg},
  year = {1995},
  journal = {Journal of the Royal Statistical Society Series B: Statistical Methodology},
  doi = {10.1111/j.2517-6161.1995.tb02031.x}
}""",
    },
    {
        "source_id": "S3_LIT_18",
        "bib_key": "Nosek2018the",
        "title": "The preregistration revolution",
        "authors": ["Brian A. Nosek", "Charles R. Ebersole", "Alexander C. DeHaven", "David T. Mellor"],
        "year": 2018,
        "venue": "Proceedings of the National Academy of Sciences",
        "doi": "10.1073/pnas.1708274114",
        "url": "https://doi.org/10.1073/pnas.1708274114",
        "evidence_tier": "E1",
        "bibtex": """@article{Nosek2018the,
  title = {The preregistration revolution},
  author = {Brian A. Nosek and Charles R. Ebersole and Alexander C. DeHaven and David T. Mellor},
  year = {2018},
  journal = {Proceedings of the National Academy of Sciences},
  doi = {10.1073/pnas.1708274114}
}""",
    },
]


def _existing_ids(path: Path, key: str) -> set[str]:
    if not path.exists():
        return set()
    return {json.loads(ln)[key] for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()}


def main() -> None:
    (STUDY_DIR / "paper").mkdir(parents=True, exist_ok=True)
    (STUDY_DIR / "data").mkdir(parents=True, exist_ok=True)

    bib_text = "\n\n".join(p["bibtex"] for p in VERIFIED_PAPERS) + "\n"
    bib_path = STUDY_DIR / "paper" / "references.bib"
    bib_path.write_text(bib_text, encoding="utf-8")

    manifest_path = STUDY_DIR / "data" / "lit_triangulation.json"
    manifest_path.write_text(json.dumps(VERIFIED_PAPERS, indent=2), encoding="utf-8")
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()

    existing_sources = _existing_ids(STUDY_DIR / "sources.jsonl", "source_id")
    for p in VERIFIED_PAPERS:
        if p["source_id"] not in existing_sources:
            lab_core.log_source(
                study_dir=str(STUDY_DIR),
                source_id=p["source_id"],
                title=p["title"],
                url=p["url"],
                source_type="paper",
                year=p["year"],
                authors=p["authors"],
                doi=p["doi"] or None,
                evidence_tier=p["evidence_tier"],
                is_retracted=False,
            )

    existing_ev = _existing_ids(STUDY_DIR / "evidence.jsonl", "evidence_id")
    lit_evidence = [
        (
            "E3_LIT_01",
            "S3_LIT_02",
            "PyPitfall (arXiv:2507.18075) analyzed 378,573 PyPI packages, identifying 4,655 explicitly requiring "
            "known-vulnerable versions and 141,044 permitting vulnerable versions via loose constraints.",
            "arXiv:2507.18075v1 Abstract",
        ),
        (
            "E3_LIT_02",
            "S3_LIT_01",
            "Alfadel et al. (2023) analyzed Python ecosystem security vulnerabilities, documenting discovery-to-fix "
            "lag and propagation across dependent PyPI projects prior to the 2024-2026 LLM/agent wave.",
            "DOI:10.1007/s10664-022-10278-4",
        ),
        (
            "E3_LIT_03",
            "S3_LIT_03",
            "PatchRisk (arXiv:2609.13719v2) demonstrates leakage-aware forecasting across 9,007 OSV/deps.dev "
            "dependency graphs, confirming future transitive exposure hinges on dependency topology.",
            "arXiv:2609.13719v2 Abstract",
        ),
        (
            "E3_LIT_04",
            "S3_LIT_04",
            "Hasan et al. (2026, TOSEM) evaluated 1,899 open-source MCP servers, finding 7.2% contain general "
            "vulnerabilities and 5.5% exhibit tool-poisoning flaws alongside maintainability decay.",
            "DOI:10.1145/3814959",
        ),
    ]
    for eid, sid, quote, loc in lit_evidence:
        if eid not in existing_ev:
            lab_core.log_evidence(
                study_dir=str(STUDY_DIR),
                evidence_id=eid,
                source_id=sid,
                quote_or_metric=quote,
                locator=loc,
                sha256=manifest_sha,
            )

    existing_claims = _existing_ids(STUDY_DIR / "claims.jsonl", "claim_id")
    lit_claims = [
        (
            "C3_LIT_01",
            "Ecosystem-wide PyPI studies document loose constraint permitting of vulnerable transitive dependencies "
            "(PyPitfall, Alfadel et al. 2023), while graph topology predicts downstream advisory exposure (PatchRisk).",
            ["E3_LIT_01", "E3_LIT_02", "E3_LIT_03"],
            "supported",
        ),
        (
            "C3_LIT_02",
            "Emerging AI/agent tooling ecosystems (1,899 MCP servers in Hasan et al. 2026) show rapid growth and "
            "security flaws, motivating a paired comparison of AI-agent vs. matched scientific Python manifests.",
            ["E3_LIT_04"],
            "supported",
        ),
    ]
    for cid, stmt, eids, status in lit_claims:
        if cid not in existing_claims:
            lab_core.log_claim(
                study_dir=str(STUDY_DIR),
                claim_id=cid,
                statement=stmt,
                evidence_ids=eids,
                status=status,
            )

    audit = lab_core.audit_study_ledger(str(STUDY_DIR))
    print(json.dumps({"bib_count": len(VERIFIED_PAPERS), "manifest_sha256": manifest_sha, "audit": audit}, indent=2))
    assert audit["passed"] is True, f"Audit failed: {audit}"


if __name__ == "__main__":
    main()
