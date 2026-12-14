# Studying English alongside another foreign language in EU upper secondary education

[中文](readme_cn.md)

## 1. Study and scope

The outcome is the share of pupils studying English and at least one other modern foreign language **in the same school year**. Eurostat publishes separate totals by language and number of languages. The study bounds their intersection and compares general (ISCED 34) with vocational (ISCED 35) education. RQ1–2 concern the change and level of the gap across GDP levels. RQ3 compares curriculum requirements. RQ4 decomposes the gap into English participation and joint study conditional on English. These are aggregate associations and accounting identities. Individual trajectories, proficiency and causal effects cannot be inferred.

Of 275 candidate country–years, 135 pairs (270 programme records) in 22 countries remain, covering school years ending in 2014–2024. The fitted gap stays positive between 75% and 100% of EU GDP per capita. The simultaneous interval excludes a 20 percentage point narrowing but allows either direction. The endpoints and threshold were selected after initial estimates. Longer compulsory study in general education is associated with a larger gap. Conditional joint study contributes more than English participation.

**Start offline with §5.** All processed inputs needed for the reported statistics are included. The optional reconstruction in §4 needs external originals. The package contains neither manuscript files nor rendered figures or tables.

## 2. Repository

```text
.
├── readme.md / readme_cn.md
├── requirements.txt
├── code/
│   ├── run.py, common.py, sources.csv, acquire.py
│   ├── rebuild.py, data_build.py, gdp_link.py, language_audit.py, scope.py
│   ├── volumes.py, policy.py, fields.py, stages.py
│   ├── analysis.py, bounds.py, magnitude.py, simultaneous.py, diagnostics.py
│   ├── linear.py, economy.py, institution.py, primary.py, diagnose.py
│   ├── verify_numerical.py, income.R, checks.R
│   ├── tables.py, curves.py
│   └── figures/  (fig*.py, _style.py, paperfig.mplstyle)
├── data/
│   ├── audit.csv, named_counts.csv, questionnaire_scope.csv
│   ├── gdp.csv, clv_volume.csv
│   └── policy_rules.csv, matched_pairs.csv, fields.csv
└── results/
    ├── stages.csv, estimates.csv, joint_evidence.csv
    ├── coverage_grid.csv, income_support.csv, applicability.csv
    ├── income_weights.csv, gdp_envelope.csv, policy_ecdf.csv
    ├── leave_country_out.csv
    └── verification/  (linear_program_check.csv, R_crosscheck.csv, R_errors.csv)
```

`data/` contains screened inputs and audit fields. `results/` contains archived numerical outputs. CSV files are UTF-8 with headers. Use `geo,time` for pairs, add `isced11` for programmes, and use `geo,year` for GDP. Empty cells can indicate missing or inapplicable values. Do not fill missing enrolments with zero. `run.py` creates `build/` locally for outputs, caches and temporary files. Repeated commands replace their own generated outputs.

## 3. Environment

Run from this directory in a POSIX shell. Tested on Linux with Python 3.12.3. The pip environment uses NumPy 1.26.4, pandas 2.1.4, SciPy 1.11.4, openpyxl 3.1.2 and Matplotlib 3.8.4. Keep assertions enabled.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --index-url https://pypi.org/simple -r requirements.txt
```

- Figures use Chinese labels and the noninteractive Agg backend. Install Noto Sans SC Regular and Bold with fontconfig (`fc-match`), or set `FIGURE_CHINESE_FONT` to a local Chinese font file. A substituted font can change layout.
- `checks` needs base R (`Rscript` 4.3.3 tested). The LP uses SciPy HiGHS. Only raw reconstruction needs Poppler `pdftotext` (24.02.0 tested) and the Excel reader. No LaTeX, GPU, trained weights or API keys are needed.

## 4. Original sources and optional reconstruction

[code/sources.csv](code/sources.csv) lists all 43 required external files with exact request URLs, access times (13 December 2026) and SHA-256 hashes. Download each `url` as the original response, following redirects, and save it under **a separate sibling folder** `../raw/` using the corresponding `file` path. Create `../raw/deepening/` for the six entries with that prefix. Preserve bytes, query parameters and filenames. For example, save the first response as `../raw/lang01_english.json`. The Cyprus URL ends in .xlsx but the recorded response is a PDF named `cy_uoe.pdf`. Keep this folder dedicated to the listed snapshots.

| Source and vintage | Files relative to ../raw/ | Coverage and fields |
|---|---|---|
| Eurostat UOE, 2026-11-25 | `lang01_english.json`, `lang01_all.json`, `lang02_number.json`, `lang03_mean.json` | [lang01](https://doi.org/10.2908/educ_uoe_lang01) English and language totals, [lang02](https://doi.org/10.2908/educ_uoe_lang02) age TOTAL and n_lang, [lang03](https://doi.org/10.2908/educ_uoe_lang03) mean. Annual NR counts, PC percentages where available, value/status, geo, time, isced11. English and counts start in 2013, detail and mean in 2014, through 2024. |
| Eurostat UOE metadata | `language_footnotes.xlsx`, 27 `??_uoe*.pdf` files | Footnotes sheet and national questionnaires for 25 countries, including separate Belgian and Spanish files. Review Q2.2 and cumulative reporting. |
| World Bank WDI, 2026-11-11 | `wdi_gdp.json`, `wdi_gdp_EUU.json` | [NY.GDP.PCAP.PP.KD](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD), constant 2021 international dollars per person, 2010–2024. ISO3, date, value and EUU. EL maps to GRC. |
| Eurostat [nama_10_pc](https://doi.org/10.2908/nama_10_pc), 2026-12-10 | `estat_gdp_pps.json`, `deepening/volumes.json` | B1GQ, current PPS per capita and EU27_2020 index, 2010–2024. Chain-linked 2020 euros per person and percentage growth, 2010–2023. |
| Eurostat UOE, 2026-12-07 | `enrs04_vet.json`, `deepening/fields.json` | [enrs04](https://doi.org/10.2908/educ_uoe_enrs04) enrolment totals 2013–2024 and [enra03](https://doi.org/10.2908/educ_uoe_enra03) ED35 fields 2014–2024, both sexes combined, NR, iscedf13 and flags. |
| Eurydice | `deepening/mobility2016.pdf`, `deepening/mobility2019.pdf`, `deepening/mobility2023.pdf`, `eurydice2023_ba.pdf`, `deepening/key2017.pdf` | Mobility Scoreboard Fig. 2.3 for 2015/16, 2018/19 and 2022/23. Key Data 2023 Fig. B6 for 2021/22. Key Data 2017 Fig. B8 checks the Slovakia classification conflict. |

Credit Eurostat and follow its [reuse notice](https://ec.europa.eu/eurostat/help/copyright-notice). The source inventory records [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the WDI indicator. Credit the World Bank and identify transformations. Each publication retains its own terms. Source access does not imply redistribution rights for the original files.

```bash
python -s -B code/run.py sources --raw ../raw
python -s -B code/run.py rebuild --raw ../raw
python -s -B code/run.py stats --rebuilt
python -s -B code/run.py checks --rebuilt
python -s -B code/run.py tables --computed
python -s -B code/run.py figures --computed
```

`sources` verifies local hashes without network access. `rebuild` repeats verification, decodes JSON-stat and WDI, extracts notes, checks margins, applies the bounds, matches GDP, questionnaires, curriculum and fields, and calculates pair-level components. It writes the eight data files above plus intermediate audit CSVs to `build/rebuilt/data/` and the pair results to `build/rebuilt/results/stages.csv`. Intermediate files such as `track_audit.csv`, `language_audit.csv` and `policy_sources.csv` are regenerated on demand. `--rebuilt` selects these rebuilt inputs. In this mode the R checks also derive the bounds and components from the processed counts.

Live APIs and annexes may change or disappear. Exact reconstruction requires the recorded releases. After inspecting changed responses, `python -s -B code/run.py rebuild --raw ../raw --allow-revised` permits different hashes, reports changes and retains sample and schema checks. Missing files still stop reconstruction. Revised inputs can fail these checks or the comparison with archived results. Use §5 for the published sample.

## 5. Offline reproduction

To render directly from archived results, run the following two commands.

```bash
python -s -B code/run.py tables
python -s -B code/run.py figures
```

To recompute the statistics from the delivered pair bounds and components, run the following sequence. The independent checks are optional.

```bash
python -s -B code/run.py stats
python -s -B code/run.py checks
python -s -B code/run.py tables --computed
python -s -B code/run.py figures --computed
```

| Step | Input and output |
|---|---|
| `stats` | Reads `data/` and `results/stages.csv`. Reuses the row labels and order of `results/estimates.csv`. Fits the projections, re-estimates after deleting each country, tests hypotheses, constructs the plotting series and compares nine CSVs against the archive (absolute tolerance 1e-7). See `build/stats/estimates.csv`, `joint_evidence.csv`, model tables, weights and deletions. `build/stats/stages.csv` contains aggregate statistics, whereas `results/stages.csv` is pair-level. |
| `checks` | After matching `stats`, uses processed language counts, economic weights and statistical outputs. Writes `linear_program_check.csv`, `R_crosscheck.csv` and `R_check.csv` in `build/stats/`. |
| `tables` | Reads `estimates.csv` and `applicability.csv` in `results/` or, with `--computed`, `build/stats/`. Writes seven CSVs to `build/tables/` for Table 1 and S1, S2A, S2B, S3–S5. Preserve text formatting to see trailing zeros. |
| `figures` | Same input directory selection. Writes six figures as PDF, 600 dpi PNG and SVG to `build/figures/`. Edit the corresponding scripts and shared style in `code/figures/`. |

## 6. Paper crosswalk

Use the `id` column in [estimates.csv](results/estimates.csv) unless another file is named. `n,G` count pairs and countries. `lo,hi` bound the estimand, `se_lo,se_hi` are endpoint standard errors, and `ci90_*` and `ci95_*` give outer limits. Rates are percentages. Gaps, contributions, changes and their intervals are percentage points (pp). `p_raw` and `p_adj` are unadjusted and adjusted probabilities. `tables.py` lists each table's row order. S4A suppresses tests. S4B uses `english_gap` and `conditional_gap` for the two rate gaps. S5B reports `fine_coverage` and `fine_joint_stage` after standardisation and their `_raw` counterparts before it. S4B uses three decimals for the two rate gaps and their intervals. Scientific notation uses e in CSV.

| Paper item | Data, computation and reading |
|---|---|
| Table 1 | `difference_main`, `at75_main`, `at100_main`, `H2`, `H3` in that order. Estimates [−0.57, 5.72], [31.06, 38.87], [34.20, 40.87], [26.23, 38.03], [19.29, 26.89]. Adjusted p = 0.0114, 0.0145, 0.0031, 0.0448, 0.0219. |
| Fig. 1, S1 table | `fig1_income.py`, `analysis.py`, `magnitude.py`, `curves.py`. Panel a combines `income_weights.csv` at sign changes and interpolates simultaneous limits on the log scale in `gdp_envelope.csv`. Panels b–c and S1 use `difference_*`, `at75_*`, `at100_*` and S1 also uses `step10_*`. Suffixes are `main`, `preterm3`, `equal_country`, `estat_pps`. Main change CI [−17.43, 24.01]. S1 notes use `p_adj_plus20` and `p_bundle` on difference rows, maximum joint p = 0.0182. |
| Fig. S1, S2A table, supplement §1 | `figS1_income_diagnostics.py`, `diagnostics.py`. Panels a–b use `coverage_grid.csv` and `income_support.csv`. Panels c–d use `applicability.csv`, including `original_E_and_counts` (K=0), `relax_notes` (148 arithmetically valid pairs after the timing screen), `balanced_max` (largest complete block of ≥5 consecutive years, 2019–2024, 48 pairs, 8 countries) and 22 `delete_*` rows. Unadjusted 95% CI [−27.07, 34.07] for the balanced sample. Scaled joint p > 0.10 after BG, FI or LU deletion (0.1569, 0.1076, 0.1034). `removed_leverage` is the share of within-year log-GDP variation. `BG2024_*` gives 66.94–75.89%, 9.81–40.24% and 26.70–66.08 pp. |
| Fig. S2, S2B table | `figS2_economic_scales.py`, `economy.py`, `institution.py`. Panel a uses S1's +10% scale and simultaneous 95% limits. Panel b uses `H1a*`, country and year effects, 132 pairs in 19 countries with repeated observations, chain volumes, WDI, country weighting or exclusion of countries spanning a break (111/16). The 2.66% scale is exp(median absolute annual log change) − 1 using 25-country WDI, 2012–2022. Panel c uses `H1b*`, +10% within curriculum regime (108/20). All seven pointwise 90% intervals lie within ±5 pp. The larger one-sided p is used for equivalence. |
| Fig. 2, S3 table | `fig2_institutions.py`, `institution.py`. Panels a and c use `H2`, `H2_exact` (43/18) and `H2_country`. Suffixes `_level1` and `_level0` give fitted gaps under a common year and GDP distribution. The unsuffixed direct contrast has main CI [3.41, 58.24]. Panel b uses `policy_ecdf.csv` from `curves.py`, counting upper then lower endpoints at or below each threshold. |
| Fig. 3, S4–S5 tables | `fig3_decomposition.py`, `stages.py`, `fields.py`. Panels a–b use `english_g/v` and `conditional_g/v` (replace g/v by the track), `gap`, `coverage`, `joint_stage`, `H3`. Total gap 33.22–39.99, contributions 6.37–7.14 and 26.26–33.44. Panel c uses `*_country`, `coverage_first` with `joint_second`, and `coverage_second` with `joint_first`. Maximum p for `excess_E_first` and `excess_Q_first` is 0.0218. Panel d uses `fine_excess_raw`, `fine_excess`, `fine_excess_shift`. Adjusted CI90 [1.63, 34.97], CI95 [−1.17, 37.62], p = 0.0673. Direct shift CI95 [−6.67, 5.01]. |
| Fig. S3, S3 and S5 notes | `figS3_influence.py`, `diagnose.py`. Panel a compares `H2`, `overlap_mandate` (inside the opposite group's same-year GDP range, 81/18), `close_mandate` (same-year nearest GDP ratio ≤1.10, 58/18). Panels b–c use `leave_country_out.csv`. Five of 20 H2 intervals cover zero (CZ, LU, PL, PT, RO). All 22 H3 intervals stay positive, maximum raw p = 0.0138. |

## 7. Methods and archived outputs

- **Selection and bounds.** `data_build.py` excludes IE and MT, screens counts in tenths, checks reported percentages within 0.0500001 pp, applies flags b/d/m/u and coded footnotes (`note_risk`). `language_audit.py` checks registration totals, means and single-language capacity. `scope.py` excludes the cumulative Swedish series. In `audit.csv`, `eligible` selects the main sample and `inclusion` gives the first exclusion category. Suffixes g/v denote general/vocational. N is enrolment, E English, Z zero languages, A at least one, S exactly one, M at least two. From unflagged named non-English counts C in `named_counts.csv`, K = Σ max(0,C−M), excluding OTH and UNK. `other_singles_min` stores K. `L_new,U_new` store 100 × max(0,E−S+K)/N and 100 × min(E,M)/N. Gap bounds are general lower minus vocational upper and vice versa.
- **Economic projections.** School end year t uses t−2 GDP or the geometric mean from t−4 to t−2. The relative series divide by the corresponding EU aggregate. `z_wdi,z_pre3,z_pps` use log ratios in log(1.1) units. Fit with year effects. Contrast 100% minus 75% directly with multiplier log(4/3)/log(1.1). Test against −20 pp and test levels against zero. `simultaneous.py` fixes Bonferroni at the historical 92 (80 scalar comparisons plus 12 conjunctions). The joint p is the largest of three adjusted values. S2A uses min(1,92 × largest raw p).
- **Curriculum.** `policy.py` encodes the reports with page-text checks. Match the nearest of 2016, 2019, 2022, 2023 within one year, breaking ties earlier. Unclassified records stay excluded. Of 108 matches, 43 are exact and 65 adjacent. `mandate=1` means longer minimum simultaneous study of at least two compulsory languages in general education (54/9 versus 54/11). The vocational rules largely cover tertiary-entry pathways. No within-country group changes were observed. The model includes the group indicator, log GDP per person and year effects.
- **Decomposition.** For English share e=E/N, joint share j and q=j/e, `stages.components` evaluates all four endpoint pairs. A=50(e_g−e_v)(q_g+q_v) and B=50(q_g−q_v)(e_g+e_v) in pp. Bound B−A directly. [stages.csv](results/stages.csv) stores pair-level extrema including both substitution orders. For S5B, `detail_ok` selects 101 pairs in 17 countries after hierarchy and enrolment checks. F041, F1013 and F1015 denote business and administration, hotels and restaurants, and travel, tourism and leisure. Shares are 10 × counts/TOTAL. Standardise to each year's pooled vocational enrolment shares, averaging over the sample year distribution.
- **Inference.** Pair weights are equal unless countries receive equal total weight. `bounds.py` and `linear.py` combine contrast weights before choosing endpoints by sign. Country delete-one jackknife standard errors use t with G−1 degrees of freedom. `primary.py` and `diagnose.py` apply Holm to H1a/H1b/H2/H3. In `joint_evidence.csv`, `holm_main` uses 0.05. `holm_conjunction` and `holm_extended` adjust maxima over specifications at 0.10, the latter adding break and field checks. Extended p = 0.0663, 0.0672, 0.0672, 0.0673. S4's two rate gaps and two contributions have a separate Holm family.

The study uses deterministic statistical procedures. No train/test split, seed, predictive model training, algorithm benchmark or ablation is involved. The upstream named-language bound construction and four-corner decomposition are isolated in `rebuild`. **Their existing outputs were reused without rerunning these two procedures for this delivery.**

## 8. Verification and limits

- All 43 local source hashes matched. Read-only checks covered 24 key, count and GDP columns for 275 pairs, plus GDP, chain volumes, questionnaire coding, policy rules, matching and field screening. The complete raw rebuild, revised-release mode, live downloads and fresh manual coding of maps and footnotes were not tested.
- Both the system environment and a clean pip environment ran downstream statistics, tables and figures. All 63 estimate rows and eight associated result files matched within 1e-7. The six archived-input PNGs produced with system Matplotlib 3.6.3 and Noto Sans SC were byte-identical to the paper's PNGs. The 3.8.4 renders from recomputed statistics differ at file level. Numerical figure inputs matched. Exact rendering across environments is not guaranteed.
- **One display discrepancy in 389 table cells** across 69 rows. S1 prints 0.000129 for the raw p of `at75_estat_pps`. The original endpoint output gives 0.000129578253847179, consistent with the archive and recomputation. Six-decimal rounding gives 0.000130. The adjusted p remains 0.0119. The other 388 cells matched after normalising mathematical notation. Literature examples are cited background, outside the study estimates.
- The LP checked 24 endpoints (four specifications × slope10, at75, at100 × two bounds). Base R checked 12 economic contrasts and 25 school comparisons from fixed pair outcomes. Maximum absolute differences were below 3e-13, 3e-8 and 2e-12 respectively. Historical errors in `results/verification/R_errors.csv` explain the supplement's 29 comparisons and maximum of about 1.23e-8. Four were youth survey checks, including the maximum (`Y18-24_linked`). Only their error entries are retained. We did not include or rerun the youth extension.
