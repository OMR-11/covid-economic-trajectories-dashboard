# COVID-19 and Economic Trajectories: Interactive Dashboard

**SDS 3786 course project · University of Ottawa**  
Authors: Oumar Laouan and Gabka Sobdibé Pebah.

An interactive Python dashboard exploring economic conditions across countries and territories before and during COVID-19 (2018–2022). The analysis compares GDP growth, unemployment and inflation against a 2018–2019 baseline and explores their associations with reported health indicators. The notebook and dashboard interface are in French.

## Dashboard features

- Economic trends and departures from the pre-pandemic baseline
- Interactive world map and country rankings
- Reported deaths per million versus GDP growth
- Economic profiles from K-means clustering
- Continental distributions and a detailed table with CSV export
- Global continent, country and cluster filters; separate local panel controls

## Analysis previews

![Median economic indicators, 2018–2022](figures/economic_trends.png)

*Median GDP growth, inflation and unemployment for complete country panels; shaded years mark the pandemic period.*

![Median economic differences by exploratory group](figures/cluster_profiles.png)

*Cluster profiles show median percentage-point differences from the 2018–2019 baseline.*

## Statistical workflow

1. Clean economic indicators and harmonize country identifiers with ISO/OWID codes.
2. Aggregate daily COVID-19 observations to annual measures. Preserve missing values and apply a 90% availability threshold to relevant indicators; this threshold measures availability in the source, not completeness of real-world reporting.
3. Join country-year observations, validate uniqueness and perform exploratory analysis, including Spearman rank correlations.
4. Construct six economic features from the changes in GDP growth, unemployment and inflation in 2020 and 2022 relative to the mean of 2018–2019. Apply a signed log transformation and standardization.
5. Compare K-means solutions for k = 2–6 using silhouette scores; assess initialization sensitivity via the adjusted Rand index (ARI).

## Reproduced results

| Measure | Result |
| --- | ---: |
| Countries and territories | 217 |
| Country-year records | 1,085 |
| Complete country profiles available for clustering | 161 |
| Selected exploratory number of clusters | 3 |
| Cluster sizes | 81, 8, 72 |
| Silhouette score | 0.178 |
| ARI across initializations (minimum / median) | 0.389 / 1.000 |
| 2020 Spearman correlation: deaths per million vs GDP growth | -0.349 (n = 205) |

The low silhouette and variable initialization stability suggest weakly separated, exploratory groups. Correlations describe associations, not causal effects. Missing data and differences in reporting affect cross-country comparisons. These figures were reproduced by executing every analysis cell in the refactored notebook against the supplied original CSVs. A newer OWID snapshot may yield different results.

## Repository structure

```text
covid19_dashboard.ipynb   Data preparation, exploration and clustering
app.py                    Standalone interactive Panel application
requirements.txt          Python dependencies
figures/                  Reproduced analysis previews
tests/smoke_dashboard.py  Dashboard behavior checks
.gitignore                Excludes raw data, generated tables and caches
```

## Data and reproducibility

- Economic indicators: [Global Economic Indicators (2010–2025)](https://www.kaggle.com/datasets/tanishksharma9905/global-economic-indicators-20102025). Download the project's economic CSV and place exactly one file matching `world_bank_data_2025*.csv` in the repository root. A different version or schema may require adaptation. The cleaned column names required are `country_id`, `country_name`, `year`, `gdp_growth_annual`, `inflation_cpi`, `unemployment_rate`, `gdp_per_capita_current_usd`.
- COVID-19: [Our World in Data](https://github.com/owid/covid-19-data). The notebook first reuses a local cache, then checks for `COVID-19.csv` in the repository root. If neither exists, it downloads the [compact dataset](https://catalog.ourworldindata.org/garden/covid/latest/compact/compact.csv), filters 2020–2022 and caches it locally. It records provenance in `provenance_covid.json` (including a SHA-256 checksum when using a local CSV). To switch data sources, remove or archive the existing cache before rerunning this cell. Keep a verified original cache if exact replication is required; the live URL may change.

The supplied `COVID-19.csv` snapshot was validated: 617,667 rows across 2020–2026; 282,237 rows for 2020–2022, 239 distinct country/territory codes, and 715 annual country-year records, matching the corresponding saved notebook counts. No duplicate country-date or country-code/date records were found in the relevant subset. Both supplied datasets were subsequently used to rerun the full analysis, with all reported results reproduced. The economic snapshot has 3,472 rows before period filtering; its SHA-256 is `a791ac417de0fa78e3cc51bbce5ad1a1426e21d5ddfd714b9c2b970cb444e73d`.

SHA-256 of the supplied COVID snapshot: `7481c676492771e8425b118eaa983e987dd7312989ddcf7c67de09e635c53abc`.

Source data and generated datasets are not redistributed here. Consult each source's terms for reuse.

## Run locally

From the repository root, using a compatible Python 3 environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
jupyter lab
```

Open `covid19_dashboard.ipynb` and run all cells in order, with the economic CSV available. The notebook generates `donnees_projet_avec_groupes.csv` for the dashboard. Once preprocessing is finished, open a second terminal in the repository root with the same virtual environment active:

```bash
panel serve app.py --show
```

The interactive dashboard opens in your browser. Each server session creates its own widgets and callbacks.

## Validation

All analysis cells executed successfully with Python 3.12.16, pandas 2.2.3, NumPy 2.3.5, scikit-learn 1.8.0, SciPy 1.17.0, pycountry 26.2.16, Matplotlib 3.10.8 and seaborn 0.13.2. The dashboard was instantiated with Panel 1.11.2 and Plotly 6.5.0. Smoke tests checked all eight panels, Bokeh document construction, global/independent local filters, empty results, independent sessions, reset and CSV export. Browser-level visual interaction was not tested.

After generating the dashboard data, run the checks with:

```bash
python tests/smoke_dashboard.py
```

The checks use the supplied original snapshots and expect their reproduced dimensions.

## Technologies

Python · pandas · NumPy · SciPy · scikit-learn · Matplotlib · seaborn · Panel · Plotly · Jupyter
