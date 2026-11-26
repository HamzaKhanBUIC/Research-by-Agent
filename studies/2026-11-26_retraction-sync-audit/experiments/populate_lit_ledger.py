"""Populate Study 1 Stage 1 verified literature sources, evidence, and BibTeX."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402

BIBTEX_ENTRIES = r"""@misc{Hauschke2024non,
  title = {(Non-)retracted academic papers in OpenAlex},
  author = {Christian Hauschke and Serhii Nazarovets},
  year = {2024},
  eprint = {2403.13339},
  archivePrefix = {arXiv},
  primaryClass = {cs.DL},
  url = {https://arxiv.org/abs/2403.13339},
}

@misc{Hendricks2023crossref,
  title = {Crossref acquires Retraction Watch data and opens it for the scientific community},
  author = {Ginny Hendricks and Rachael Lammey},
  year = {2023},
  doi = {10.13003/c23rw1d9},
}

@inproceedings{Schneider2023assessing,
  title = {Assessing the agreement in retraction indexing across 4 multidisciplinary sources: Crossref, Retraction Watch, Scopus, and Web of Science},
  author = {Jodi Schneider and J. Lee and Heng Zheng and Malik Oyewale Salami},
  year = {2023},
  booktitle = {International Conference on Science, Technology and Innovation Indicators (STI)},
  doi = {10.55835/6441e5cae04dbe5586d06a5f},
}

@misc{Singh2026asking,
  title = {Asking Retraction Watch Twice: Retraction Data Revise Their Own Past},
  author = {Tanay Pratap Singh},
  year = {2026},
  howpublished = {MetArXiv (OSF Preprints)},
  doi = {10.31222/osf.io/9wgpy_v2},
}

@misc{Salami2026redacted,
  title = {Redacted Dataset for Analyzing the Consistency of Retraction Indexing},
  author = {Malik Oyewale Salami and Corinne McCumber},
  year = {2026},
  howpublished = {Illinois Data Bank},
  doi = {10.13012/b2idb-8114408_v2},
}

@article{Shepperd2023an,
  title = {An analysis of retracted papers in Computer Science},
  author = {Martin Shepperd and Leila Yousefi},
  year = {2023},
  journal = {PLOS ONE},
  doi = {10.1371/journal.pone.0285383},
}

@article{Marcus2022how,
  title = {How to Stop the Unknowing Citation of Retracted Papers},
  author = {Adam Marcus and Alison J. Abritis and Ivan Oransky},
  year = {2022},
  journal = {Anesthesiology},
  doi = {10.1097/aln.0000000000004333},
}

@article{BarIlan2017post,
  title = {Post retraction citations in context: a case study},
  author = {Judit Bar-Ilan and Gali Halevi},
  year = {2017},
  journal = {Scientometrics},
  doi = {10.1007/s11192-017-2242-0},
}

@article{CandalPedreira2020does,
  title = {Does retraction after misconduct have an impact on citations? A pre--post study},
  author = {Cristina Candal-Pedreira and Alberto Ruano-Ravina and Esteve Fern{\'a}ndez and Jorge Ramos and Isabel Campos-Varela and M{\'o}nica P{\'e}rez-R{\'i}os},
  year = {2020},
  journal = {BMJ Global Health},
  doi = {10.1136/bmjgh-2020-003719},
}

@article{Sharma2023a,
  title = {A systematic review of retractions in biomedical research publications: reasons for retractions and their citations in Indian affiliations},
  author = {Pratibha Sharma and Bhavya Sharma and Asad Reza and Krishna Kishore Inampudi and Rajinder K. Dhamija},
  year = {2023},
  journal = {Humanities and Social Sciences Communications},
  doi = {10.1057/s41599-023-02095-x},
}

@misc{Thelwall2025is,
  title = {Is OpenAlex Suitable for Research Quality Evaluation and Which Citation Indicator is Best?},
  author = {Mike Thelwall and Xiaorui Jiang},
  year = {2025},
  eprint = {2502.18427},
  archivePrefix = {arXiv},
  primaryClass = {cs.DL},
  url = {https://arxiv.org/abs/2502.18427},
}

@article{Culbert2025reference,
  title = {Reference coverage analysis of OpenAlex compared to Web of Science and Scopus},
  author = {Jack H. Culbert and Anne Hobert and Najko Jahn and Nick Haupka and Marion Andrea Schmidt and Paul Donner and Philipp Mayr},
  year = {2025},
  journal = {Scientometrics},
  doi = {10.1007/s11192-025-05293-3},
}

@article{Nosek2018the,
  title = {The preregistration revolution},
  author = {Brian A. Nosek and Charles R. Ebersole and Alexander C. DeHaven and David T. Mellor},
  year = {2018},
  journal = {Proceedings of the National Academy of Sciences},
  doi = {10.1073/pnas.1708274114},
}

@article{Benjamini1995controlling,
  title = {Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing},
  author = {Yoav Benjamini and Yosef Hochberg},
  year = {1995},
  journal = {Journal of the Royal Statistical Society Series B: Statistical Methodology},
  doi = {10.1111/j.2517-6161.1995.tb02031.x},
}
"""

SOURCES = [
    ("S_LIT_01", "(Non-)retracted academic papers in OpenAlex", "https://arxiv.org/abs/2403.13339", "preprint", 2024, ["Christian Hauschke", "Serhii Nazarovets"], None, "E2"),
    ("S_LIT_02", "Crossref acquires Retraction Watch data and opens it for the scientific community", "https://doi.org/10.13003/c23rw1d9", "report", 2023, ["Ginny Hendricks", "Rachael Lammey"], "10.13003/c23rw1d9", "E1"),
    ("S_LIT_03", "Assessing the agreement in retraction indexing across 4 multidisciplinary sources", "https://doi.org/10.55835/6441e5cae04dbe5586d06a5f", "conference", 2023, ["Jodi Schneider", "J. Lee", "Heng Zheng", "Malik Oyewale Salami"], "10.55835/6441e5cae04dbe5586d06a5f", "E1"),
    ("S_LIT_04", "Asking Retraction Watch Twice: Retraction Data Revise Their Own Past", "https://doi.org/10.31222/osf.io/9wgpy_v2", "preprint", 2026, ["Tanay Pratap Singh"], "10.31222/osf.io/9wgpy_v2", "E2"),
    ("S_LIT_05", "Redacted Dataset for Analyzing the Consistency of Retraction Indexing", "https://doi.org/10.13012/b2idb-8114408_v2", "dataset", 2026, ["Malik Oyewale Salami", "Corinne McCumber"], "10.13012/b2idb-8114408_v2", "E1"),
    ("S_LIT_06", "An analysis of retracted papers in Computer Science", "https://doi.org/10.1371/journal.pone.0285383", "journal-article", 2023, ["Martin Shepperd", "Leila Yousefi"], "10.1371/journal.pone.0285383", "E1"),
    ("S_LIT_07", "How to Stop the Unknowing Citation of Retracted Papers", "https://doi.org/10.1097/aln.0000000000004333", "journal-article", 2022, ["Adam Marcus", "Alison J. Abritis", "Ivan Oransky"], "10.1097/aln.0000000000004333", "E1"),
    ("S_LIT_08", "Post retraction citations in context: a case study", "https://doi.org/10.1007/s11192-017-2242-0", "journal-article", 2017, ["Judit Bar-Ilan", "Gali Halevi"], "10.1007/s11192-017-2242-0", "E1"),
    ("S_LIT_09", "Does retraction after misconduct have an impact on citations? A pre-post study", "https://doi.org/10.1136/bmjgh-2020-003719", "journal-article", 2020, ["Cristina Candal-Pedreira", "et al."], "10.1136/bmjgh-2020-003719", "E1"),
    ("S_LIT_10", "A systematic review of retractions in biomedical research publications", "https://doi.org/10.1057/s41599-023-02095-x", "journal-article", 2023, ["Pratibha Sharma", "et al."], "10.1057/s41599-023-02095-x", "E1"),
    ("S_LIT_11", "Is OpenAlex Suitable for Research Quality Evaluation and Which Citation Indicator is Best?", "https://arxiv.org/abs/2502.18427", "preprint", 2025, ["Mike Thelwall", "Xiaorui Jiang"], None, "E2"),
    ("S_LIT_12", "Reference coverage analysis of OpenAlex compared to Web of Science and Scopus", "https://doi.org/10.1007/s11192-025-05293-3", "journal-article", 2025, ["Jack H. Culbert", "et al."], "10.1007/s11192-025-05293-3", "E1"),
    ("S_LIT_13", "The preregistration revolution", "https://doi.org/10.1073/pnas.1708274114", "journal-article", 2018, ["Brian A. Nosek", "et al."], "10.1073/pnas.1708274114", "E1"),
    ("S_LIT_14", "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing", "https://doi.org/10.1111/j.2517-6161.1995.tb02031.x", "journal-article", 1995, ["Yoav Benjamini", "Yosef Hochberg"], "10.1111/j.2517-6161.1995.tb02031.x", "E1"),
]

EVIDENCE = [
    ("E_LIT_01", "S_LIT_01", "OpenAlex consolidated Crossref retraction metadata into a single boolean is_retracted field, causing misclassifications between 22 Dec 2023 and 19 Mar 2024.", "arXiv:2403.13339v1 Abstract"),
    ("E_LIT_02", "S_LIT_02", "Crossref acquired Retraction Watch data in 2023 and opened the dataset to the scientific community.", "DOI 10.13003/c23rw1d9 Title/Abstract"),
    ("E_LIT_03", "S_LIT_03", "Across 49,924 items from Crossref, Retraction Watch, Scopus, and Web of Science, only 1,593 (3%) agreed across all four sources; 32% lacked retraction indexing in Scopus, 7% in Crossref, and 4% in WoS.", "DOI 10.55835/6441e5cae04dbe5586d06a5f Abstract"),
    ("E_LIT_04", "S_LIT_04", "Across 39 Retraction Watch snapshots (2024-09-02 to 2026-10-16) and OpenAlex/PubMed/PMC joins on pre-2024 retractions, registries agreed on 51.5% and 49.3% of OpenAlex-flagged works were retraction notices rather than retracted papers.", "DOI 10.31222/osf.io/9wgpy_v2 Abstract"),
    ("E_LIT_05", "S_LIT_06", "Of 33,955 Retraction Watch entries (May 2022), 2,816 (~8%) were Computer Science; 56% lacked clear retraction reasons and multiple versions beyond the Version of Record persisted.", "DOI 10.1371/journal.pone.0285383 Abstract"),
    ("E_LIT_06", "S_LIT_07", "Survey of 417 citing authors showed 89% were unaware of retracted references; publishers inconsistently transmit retraction metadata to Crossref and PubMed.", "DOI 10.1097/aln.0000000000004333 Abstract"),
    ("E_LIT_07", "S_LIT_08", "Vast majority of post-retraction citations to 2014 retracted articles were positive despite publisher notices.", "DOI 10.1007/s11192-017-2242-0 Abstract"),
    ("E_LIT_08", "S_LIT_12", "On 16.8M shared publications, OpenAlex exhibits reference coverage comparable to WoS and Scopus.", "DOI 10.1007/s11192-025-05293-3 Abstract"),
    ("E_LIT_09", "S_LIT_13", "Preregistration distinguishes hypothesis testing (prediction) from hypothesis generation (postdiction).", "DOI 10.1073/pnas.1708274114"),
    ("E_LIT_10", "S_LIT_14", "Benjamini-Hochberg procedure controls false discovery rate across multiple hypothesis tests.", "DOI 10.1111/j.2517-6161.1995.tb02031.x"),
]


def main() -> None:
    paper_dir = STUDY_DIR / "paper"
    paper_dir.mkdir(parents=True, exist_ok=True)
    (paper_dir / "references.bib").write_text(BIBTEX_ENTRIES.strip() + "\n", encoding="utf-8")

    for sid, title, url, stype, yr, auths, doi, tier in SOURCES:
        lab_core.log_source(
            study_dir=str(STUDY_DIR),
            source_id=sid,
            title=title,
            url=url,
            source_type=stype,
            year=yr,
            authors=auths,
            doi=doi,
            evidence_tier=tier,
            is_retracted=False,
        )
    for eid, sid, quote, loc in EVIDENCE:
        lab_core.log_evidence(
            study_dir=str(STUDY_DIR),
            evidence_id=eid,
            source_id=sid,
            quote_or_metric=quote,
            locator=loc,
        )
    print(f"Logged {len(SOURCES)} sources and {len(EVIDENCE)} literature evidence records + references.bib")


if __name__ == "__main__":
    main()
