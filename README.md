# RGW | Resistance Genes of Wheat
A static, literature-curated catalogue of molecularly cloned wheat disease-resistance genes, including functionally characterised introgressions from wheat relatives. Intended for research reference, not a claim to be exhaustive.

## Quick start
Open `index.html` in a browser, or serve the folder using `python3 -m http.server 8000`. No build system, API, database, tracking scripts or external JavaScript dependencies.

## Data curation
- Each record links to primary literature; review papers were used to discover candidates.
- Multiple names for the same locus are retained in one record when established; co-required paired genes are grouped. Uncertain aliases and homologs are not automatically merged.
- Chromosome names may identify a wheat recipient chromosome or the donor chromosome, so they are **not standardized reference coordinates**. Unknown fields are explicitly marked; no inferred gene identifiers or sequence accessions.
- Named loci supported by molecular cloning and functional evidence are prioritised; mapping-only candidates, susceptibility genes without documented resistance alleles, and insect-only traits are excluded. Published causal-gene controversies remain explicitly flagged.
- This is version 0.2, curated December 2026. Coverage is incomplete; readers should check primary work before using any record in a manuscript or breeding decision.

### Discovery reviews
- [The Spectrum of Diverse Disease-Resistance Genes Cloned and Characterized in the Triticeae Tribe (2025)](https://doi.org/10.1146/annurev-phyto-121323-031121)
- [The diversity of cloned wheat powdery mildew resistance genes and the resistance mechanisms (2026)](https://doi.org/10.1007/s44412-026-00008-8)
- [Wheat resistance to Fusarium head blight and breeding strategies (2025)](https://doi.org/10.1007/s44297-025-00048-1)
- [Adult plant resistance genes in wheat: mechanisms, interactions, and breeding strategies for durable rust resistance (2026)](https://doi.org/10.1007/s44412-026-00020-y)

## Deployment
Push the static site files to the root of the default branch of a public GitHub repository. In **Settings → Pages**, choose **Deploy from a branch**, select the default branch and `/(root)`, then Save. Verify the live URL displayed by GitHub. For CropCoder/RGW the expected URL is https://cropcoder.github.io/RGW/ (not live until Pages deploys).

## Files
`index.html` (interface), `data.js` (browser dataset), `genes.json` and `genes.tsv` (portable dataset). All record text is paraphrased and source-linked.

\`curation.psv\` is the pipe-delimited editable source; run \`python3 build-data.py\` to regenerate all exports. Record counts are not independent physical-locus counts.

## v0.2 pre-release curation update
- Corrected Lr9/Lr58 shared-introgression evidence and Lr.ace-4A/Lr30 synonym uncertainty.
- Added direct validation and comparison references for Pm5e/RXL and Fhb7.
- Added nine records representing recent cloned genes and functional alleles, including wheat blast. Pm4b and Rmg7 are distinct functional alleles of the same 2AL locus; Yr84 and YrTD121 are grouped as related paired-NLR haplotypes.
- Counts represent curated database records, not a count of independent loci. Original v0.1 files remain preserved separately.
