# How FAIR is the metadata of geoscience datasets in German repositories?

## Question

Which FAIR properties (findable, accessible, interoperable, reusable) can a machine see in the DataCite
metadata of geoscience datasets, and where are the gaps? This pilot study checks 300 randomly drawn
records from six German repositories against 18 yes/no indicators.

## Key findings

| Repository | Mean share of indicators passed | 95 % interval |
|---|---|---|
| PANGAEA | 72 % | 70–75 |
| UFZ Data Portal | 59 % | 58–60 |
| BonaRes (ZALF) | 58 % | 56–60 |
| WDCC (DKRZ) | 50 % | 46–55 |
| GFZ Data Services | 38 % | 32–46 |
| BGR | 38 % | 35–42 |

1. **Basic metadata are common, machine-actionable metadata are rare.** 83 % of the records declare a file
   format and 72 % a licence, but only 9 % give temporal coverage, 13 % provenance and 20 % funding.
2. **Collections matter more than repositories.** 35 of the 50 GFZ records are automatic earthquake event
   records with a mean of 23 %; the other 15 reach 75 %.
3. **Identifiers are not always what the indicator name suggests.** 35 % of the records have a creator
   identifier, but only 32 % an ORCID. At BGR it is 94 % against 74 %, because the institute itself is
   often the creator.

![Indicator pass rates by repository](results/figures/fig1_indicator_heatmap.png)

More: [`docs/findings.md`](docs/findings.md), [`docs/success_stories.md`](docs/success_stories.md) and
[`results/summary.md`](results/summary.md).

## Method

- **Sample:** 50 random dataset DOIs per repository, drawn from DataCite on 16 November 2026. The DOI list
  (`data/sample_dois.csv`) and the raw metadata (`data/raw/`) are frozen in this repository.
- **Indicators:** defined in one place, [`fairgeo/indicators.py`](fairgeo/indicators.py). All 18 have equal
  weight.
- **Identifiers:** the two identifier indicators accept any scheme. The shares of ORCID and ROR are
  reported separately in `results/identifier_schemes.csv` and do not change the score.
- **Uncertainty:** bootstrap intervals for mean scores, Wilson intervals for pass rates
  (`results/pass_rate_uncertainty.csv`).

| Principle | Indicators |
|---|---|
| Findable | findable DOI · description ≥ 100 characters · keywords · creator identifier · spatial coverage · temporal coverage |
| Accessible | https landing page · size declared |
| Interoperable | file format · keywords from a vocabulary · related objects · affiliation identifier |
| Reusable | licence · machine-readable licence · open licence · provenance · funding · DataCite schema 4.x |

## Validation

- Tests confirm that the snapshot holds exactly the 300 frozen DOIs and that the published table follows
  from it.
- **The F-UJI cross-check has not been run.** `scripts/03_run_fuji.py` is prepared but needs a local F-UJI
  server. Until then, the indicators are not validated against an established tool.

## Limitations

- **Metadata only.** A low score means "not visible in DataCite", not "bad data".
- **Few accessibility indicators.** Only two could be defined from DataCite records.
- **The pooled mean (53 %) gives each repository the same weight.** Weighted by the number of datasets it
  would be 72 %, because 97 % of them belong to PANGAEA. Neither number describes "German geodata".
- **The six repositories were chosen, not sampled.** The intervals cover only the random choice of records.
- The indicators are inspired by the FAIRsFAIR metrics but are not comparable with F-UJI scores.

## Reproduce

```bash
pip install -r requirements.txt
python -m pytest
python run_all.py              # offline, from the included snapshot
python run_all.py --refetch    # also compares the snapshot with DataCite today
```

`--refetch` writes to `data/refetch/` and never changes the snapshot. Tested offline with Python 3.12 and
3.13; the live comparison is tested with simulated answers only.

## Origin of the components

| Component | Origin |
|---|---|
| Dataset metadata | DataCite (CC0) |
| Idea of the indicators | FAIR principles and FAIRsFAIR metrics |
| Indicator definitions, sampling, analysis, figures and texts | this project |

The December 2026 revision (identifier schemes, offline run, uncertainty, tests and documentation) was
made with the help of an AI assistant (Claude, Anthropic).

## Licence and citation

Code: MIT. Tables, figures and texts: CC BY 4.0. Please cite via `CITATION.cff`. Data management plan:
[`docs/DMP.md`](docs/DMP.md).

Hamed Jamalzehi, Graduate Student, Geodesy and Geoinformation Science, TU Berlin
