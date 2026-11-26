---
name: rba-literature-triangulation
description: Run Stage 1 multi-API literature triangulation across OpenAlex, arXiv, Semantic Scholar, Crossref, and Europe PMC/PubMed with mandatory retraction screening and evidence-ledger provenance. Use when gathering prior art or verifying citations for an RBA-Lab study.
---

# RBA-Lab Stage 1: Multi-API Literature Triangulation

## Procedure
1. **Start Wide, Then Narrow:** Execute 3–5 broad queries via `search_openalex` and `search_arxiv` (plus `search_europe_pmc` for biomedical topics or installed Google Science plugins) to map the landscape before drilling into specific baselines.
2. **Resolve & Screen Every Candidate:** Call `resolve_doi` on every key DOI. Reject any paper with `is_retracted: true` unless it is the explicit subject of a meta-science study.
3. **Extract Primary Evidence:** Use `extract_pdf_text` on open-access PDFs to obtain exact page numbers and SHA-256 hashes. Never quote numbers or methods from abstracts alone when full text is accessible.
4. **Populate the Provenance Chain:**
   - Call `log_source` with verified metadata and `evidence_tier` (`E1`–`E4`).
   - Call `log_evidence` with verbatim quotes/metrics and exact `locator` strings (e.g., `"page 5, Table 2"`).
   - Call `log_claim` linking every factual claim to `>=1` `evidence_id` (3+ independent sources for core assertions).
5. **Verify Gate:** Run `audit_study_ledger(study_dir)` and confirm `passed: true` before advancing to Stage 2.
