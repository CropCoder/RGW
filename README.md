# RGW | Resistance Genes of Wheat
**小麦抗病基因资源整合与信息检索平台**

RGW is an independent, public, literature-curated scientific resource for disease-resistance genes of wheat and its relatives. The catalog links reported loci, donor materials, protein classes, functional evidence and primary references. It is a research reference, not an exhaustive or clinically/breeding-validated database.

**Website:** https://cropcoder.github.io/RGW/  
**Source and feedback:** https://github.com/CropCoder/RGW · [Issues](https://github.com/CropCoder/RGW/issues)

## Platform / 平台

- Unified institutional-style bilingual header and footer on the catalog and every record page. The language switch stays visible at the right of the navigation; footer links group research, curation and open-development resources.
- Faceted catalog with live contextual counts, multiple selections (OR within a facet, AND across facets), scoped search, removable filter chips, sorting and pagination. The URL records the search state so results can be bookmarked or shared. No login is required.
- Each gene record has its own static URL, for example [Lr10](https://cropcoder.github.io/RGW/genes/lr10/) and [Fhb1/TaHRC](https://cropcoder.github.io/RGW/genes/fhb1-tahrc/). Opening the record from the catalog carries the selected query back to the catalog. Gene symbols, donor names and original bibliographic titles remain as reported.
- Weekly PubMed literature surveillance with bilingual research notes and evidence status. The newest PubMed studies do not become cloned-gene records automatically.
- Public feedback through GitHub Issues; a GitHub account is needed only to submit or discuss an issue.
- The website does not offer dataset export controls. Static resources are necessarily readable from a public source repository.
- An accessible seven-day visitor line chart uses GoatCounter when a valid site is configured. It otherwise reports that analytics is disabled or unavailable, not zero.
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

### Visitor statistics / 访问统计

Traffic counts are aggregate visits, not GitHub repository page views. The project has selected GoatCounter, with the public site code `cropcoder`. Enable [public visitor counts](https://www.goatcounter.com/help/visitor-counter) in the provider settings and verify the account email. No API key or password belongs in this repository. Once configured, the official cookieless counter sends visit metrics. When the footer is visible, the browser reads the latest seven completed UTC dates from the public counter, caches only aggregate counts for up to four hours, and distinguishes unavailable data from true zero. The responsive SVG trend chart includes an accessible daily count table; missing dates are gaps rather than zero values. The same footer is rendered on all individual records. `scripts/update_traffic.py` can also refresh a static snapshot; on error, it retains the preceding verified snapshot. Counts may lag and may undercount due to blocking or visit deduplication.

## Source files / 源文件

- `index.html` / catalog UI; `assets/site-shell.css`, `assets/site-shell.js` / common responsive header and bilingual footer; `assets/traffic-chart.css`, `assets/traffic-chart.js` / shared visitor line chart and public analytics handling.
- `curation.psv` / canonical curated gene records; `python3 build-data.py` regenerates `data.js`, `genes.json`, `genes.tsv` and the static gene detail pages. Commit all generated additions/changes together.
- `generate-gene-pages.py` and `genes/detail-template.html` / generator and bilingual shared template. `genes/<slug>/index.html` is a real static entry point; slugs derive from the lower-case gene symbol, replacing non-ASCII-alphanumeric runs with a hyphen. The generator checks for duplicate slugs. Existing generated routes are retained when a record is removed, showing an honest missing-record state.
- `genes/detail.js`, `genes/detail.css` / shared record rendering and styles. Each detail page reads the same root `data.js`, so data edits do not require separate record content maintenance.
- `reference_metadata.json` / cited primary-study bibliographic titles and known identifiers.
- `DATA_AUDIT.md` / audit methodology, coverage, and limitations.
- `literature.json` / PubMed literature feed and research notes.
- `traffic.json` / aggregate visitor statistic configuration and verified snapshot.
- `CONTRIBUTING.md` and GitHub issue templates / corrections and feedback.

## Contribution & citation

See [CONTRIBUTING.md](CONTRIBUTING.md). Use the original primary publication DOI or PMID for scientific evidence; cite the RGW website and data release when describing how the records were found. RGW is an independent resource and does not claim affiliation with NCBI. The public source is intentionally available for transparent curation; a formal code/data license has not yet been selected.
