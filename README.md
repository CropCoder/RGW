# RGW | Resistance Genes of Wheat
**小麦抗病基因资源整合与信息检索平台**

RGW is an independent, public, literature-curated scientific resource for disease-resistance genes of wheat and its relatives. The catalog links reported loci, donor materials, protein classes, functional evidence and primary references. It is a research reference, not an exhaustive or clinically/breeding-validated database.

**Website:** https://cropcoder.github.io/RGW/  
**Source and feedback:** https://github.com/CropCoder/RGW · [Issues](https://github.com/CropCoder/RGW/issues)

## Platform / 平台

- Unified institutional-style bilingual header and enterprise-style footer on the catalog, all record pages, and both legal pages. The footer presents the project mission, research resources, evidence and curation, open collaboration, and legal/privacy links.
- Faceted catalog with live contextual counts, multiple selections (OR within a facet, AND across facets), scoped search, removable filter chips, sorting and pagination. The URL records the search state so results can be bookmarked or shared. No login is required.
- Each gene record has its own static URL, for example [Lr10](https://cropcoder.github.io/RGW/genes/lr10/) and [Fhb1/TaHRC](https://cropcoder.github.io/RGW/genes/fhb1-tahrc/). Opening the record from the catalog carries the selected query back to the catalog. Gene symbols, donor names and original bibliographic titles remain as reported.
- Weekly PubMed literature surveillance with bilingual research notes and evidence status. The newest PubMed studies do not become cloned-gene records automatically.
- Public feedback through GitHub Issues; a GitHub account is needed only to submit or discuss an issue.
- The website does not offer dataset export controls. Static resources are necessarily readable from a public source repository.
- Public visit counters and the traffic chart have been removed (interface v0.7). Optional maintenance analytics remains separate from the footer, with an opt-out in the [privacy policy](https://cropcoder.github.io/RGW/privacy/).
- Pure HTML, CSS and JavaScript; no web server, registration or user database.

## Quick start / 本地预览

```sh
python3 -m http.server 8000
```

Open http://localhost:8000/ so that the static JSON resources can load. The main gene dataset is data release 0.4 (95 curated records, ten disease categories). A record is not necessarily a distinct physical locus.

## Data curation / 数据收录

- Each record links to primary literature; reviews are useful for candidate discovery.
- Multiple names for the same locus are retained in one record when established; co-required paired genes are grouped. Uncertain aliases and homologs are not automatically merged.
- Chromosome names may identify a wheat recipient chromosome or a donor chromosome; they are **not standardized reference coordinates**. Unknown fields are explicitly marked.
- Named loci supported by molecular cloning and functional evidence are prioritized. Mapping-only candidates and association signals are kept separate from curated cloned genes. Published causal-gene controversies remain flagged.
- PubMed feed entries are bibliographic metadata and research notes, not proof of a cloned gene. Only after checking primary evidence, allelic relationships, validation and donor identity should the core gene records be updated.
- Data release 0.4 audited on 2027-01-01 (seven existing records enriched with paper-reported accession metadata; no new loci). Release 0.3 initial audit on 2026-12-30. [Data audit and coverage](DATA_AUDIT.md) records additions, corrections, evidence types, source boundaries and unverified fields.

### Review literature

- [The Spectrum of Diverse Disease-Resistance Genes Cloned and Characterized in the Triticeae Tribe (2025)](https://doi.org/10.1146/annurev-phyto-121323-031121)
- [The diversity of cloned wheat powdery mildew resistance genes and the resistance mechanisms (2026)](https://doi.org/10.1007/s44412-026-00008-8)
- [Wheat resistance to Fusarium head blight and breeding strategies (2025)](https://doi.org/10.1007/s44297-025-00048-1)
- [Adult plant resistance genes in wheat: mechanisms, interactions, and breeding strategies for durable rust resistance (2026)](https://doi.org/10.1007/s44412-026-00020-y)

## Maintenance / 维护

A weekly RGW literature review searches PubMed with overlapping date windows, verifies article metadata, deduplicates PMIDs and prepares original English/Chinese notes. The published literature index is updated by an authenticated maintainer so GitHub Pages rebuilds from the main branch. Automatic candidate discovery is distinct from curation of a confirmed gene record. Failed searches must preserve existing records and not claim there were no relevant studies.

Current Pages configuration: **Deploy from a branch → main → /(root)**. Authenticated maintainer commits trigger the Pages build. A commit made using a workflow's default `GITHUB_TOKEN` does not trigger branch-source Pages builds. Do not run two independent writers to the literature index.

### Optional analytics and privacy / 隐私与可选分析

The public traffic display has been retired. `assets/analytics.js` only loads the previously selected GoatCounter counter when the production host and site configuration match and local/browser privacy preferences allow it. No public seven-day counter endpoint is queried, and the old public aggregate-cache key is cleared when possible. The analytics path excludes search query parameters; the configured referrer is empty and automatic events are disabled. No account, advertising, or user database. The legal pages do not load GoatCounter and the privacy page provides a local opt-out preference. GitHub Pages security logs remain subject to GitHub's own policy. Historical provider account settings or records are unchanged.

[Privacy policy](https://cropcoder.github.io/RGW/privacy/) · [Copyright & reuse](https://cropcoder.github.io/RGW/copyright/).


## Source files / 源文件

- `index.html` / catalog UI; `assets/site-shell.css`, `assets/site-shell.js` / common responsive header and bilingual footer; `assets/analytics.js` / optional maintenance analytics, independent of the footer.
- `curation.psv` / canonical curated gene records; `python3 build-data.py` regenerates `data.js`, `genes.json`, `genes.tsv` and the static gene detail pages. Commit all generated additions/changes together.
- `generate-gene-pages.py` and `genes/detail-template.html` / generator and bilingual shared template. `genes/<slug>/index.html` is a real static entry point; slugs derive from the lower-case gene symbol, replacing non-ASCII-alphanumeric runs with a hyphen. The generator checks for duplicate slugs. Existing generated routes are retained when a record is removed, showing an honest missing-record state.
- `genes/detail.js`, `genes/detail.css` / shared record rendering and styles. Each detail page reads the same root `data.js`, so data edits do not require separate record content maintenance.
- `reference_metadata.json` / cited primary-study bibliographic titles and known identifiers.
- `DATA_AUDIT.md` / audit methodology, coverage, and limitations.
- `literature.json` / PubMed literature feed and research notes.
- `traffic.json` / existing GoatCounter configuration (historical snapshot fields retained; no public count display).
- `privacy/index.html` and `copyright/index.html` / bilingual public policies; `assets/policy.css`, `assets/policy.js` / policy layout and language/preferences. Update the footer release label in both policies when a data release advances.
- `CONTRIBUTING.md` and GitHub issue templates / corrections and feedback.

## Contribution & citation

See [CONTRIBUTING.md](CONTRIBUTING.md). Use the original primary publication DOI or PMID for scientific evidence; cite the RGW website and data release when describing how the records were found. RGW is an independent resource and does not claim affiliation with NCBI. The public source is intentionally available for transparent curation; a formal code/data license has not yet been selected.
