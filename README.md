# EDESUR Dominicana: Causal Impact of the 2022 Tariff Adjustment on Billed Energy

![Python](https://img.shields.io/badge/Python-3.x-blue)
![DoWhy](https://img.shields.io/badge/Causal%20Inference-DoWhy-informational)
![Method](https://img.shields.io/badge/Method-TWFE%20DiD-success)
![Data](https://img.shields.io/badge/Data-datos.gob.do-lightgrey)

A reproducible causal inference study of monthly electricity billing data from **EDESUR Dominicana** (2017–2026). Using a **Two-Way Fixed Effects Difference-in-Differences (TWFE DiD)** design formalized in **DoWhy**, the project estimates the differential effect of the **January 2022 tariff adjustment** on billed energy in non-metropolitan zones relative to the metropolitan area.

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Research Question](#research-question)
3. [Data](#data)
4. [Methodology](#methodology)
5. [Results](#results)
6. [Data Quality Findings](#data-quality-findings)
7. [Limitations](#limitations)
8. [Repository Structure](#repository-structure)
9. [Reproducibility](#reproducibility)
10. [Data Source & License](#data-source--license)

---

## Executive Summary

| Item | Detail |
| :--- | :--- |
| **Outcome** | `log_gwh`: log of monthly billed energy (GWh) |
| **Treated group** | Zone 3 (Baní), Zone 4 (San Juan), Zone 5 (Barahona) |
| **Control group** | Zone 1+2 (Metropolitan: Distrito + San Cristóbal) |
| **Intervention** | Tariff adjustment, January 2022 |
| **Estimated ATT** | **+0.1164 log points (≈ +12.34%)** |
| **Panel** | 4 zones × 119 months = 476 balanced observations |
| **Robustness** | 3 of 3 DoWhy refutation tests passed |

Following the January 2022 adjustment, billed energy in non-metropolitan zones grew roughly **12.3% more** than in the metropolitan baseline, after controlling for zone, year, and month-of-year effects.

---

## Research Question

> Did the January 2022 tariff adjustment have a differential effect on billed energy in EDESUR's non-metropolitan zones compared with the metropolitan zone?

The identification strategy compares the change in billed energy before and after January 2022 between treated and control zones, under the **parallel trends** assumption.

---

## Data

- **Source:** [EDESUR – Facturación RD$ MM / GWh](https://datos.gob.do/dataset/edesur-facturacion-rd-mm-gwh), Dominican Republic Open Data Portal.
- **Frequency / coverage:** Monthly, January 2017 – November 2026.
- **Raw variables:** billing in RD$ millions, billed energy in GWh, by commercial zone.
- **Derived variable:** implied average price, `implied_price_rd_kwh = billing_rd_mm / billing_gwh` (since 1 RD$ MM / 1 GWh = 1 RD$/kWh). This is a realized average price, not the regulated tariff itself.

| Dataset | Dimensions | Description |
| :--- | :--- | :--- |
| `edesur_panel_harmonized.csv` | 5 zones × 119 months (595 rows) | Harmonized panel with all zones |
| `edesur_panel_causal_4z.csv` | 4 zones × 119 months (476 rows) | Analysis panel (Zones 1 and 2 merged) |

---

## Methodology

### 1. Panel Harmonization
`notebooks/01_eda_harmonization.ipynb`

- Standardizes **11 raw zone labels** (pre- and post-August 2025 reporting formats) into a balanced monthly panel.
- Computes implied price, log transformations, and year-over-year features.
- Flags anomalies for sensitivity analysis.

### 2. Causal Design
`notebooks/02_dag_and_did_analysis.ipynb`

- Merges Zone 1 and Zone 2 into **`Zone 1+2 - Metro`** to preserve a continuous series across the August 2025 reporting change.
- Assesses **parallel trends** visually by indexing pre-2022 monthly GWh to December 2021 = 100.
- Estimates the TWFE DiD model:

$$
\log(\text{GWh}_{it}) = \alpha_i + \gamma_t + \beta_{\text{DiD}}\,(\text{Treated}_i \times \text{Post}_t) + \varepsilon_{it}
$$

where $\alpha_i$ are zone fixed effects, $\gamma_t$ are time effects (year and month-of-year), and $\beta_{\text{DiD}}$ is the Average Treatment Effect on the Treated (ATT).

### 3. DoWhy Formalization & Refutation
`notebooks/03_refutation_tests_dowhy.ipynb`

- Declares the causal graph in DoWhy with `zone`, `year`, and `month` as common causes.
- Identifies the estimand with `model.identify_effect()` and estimates it via `backdoor.linear_regression`.
- Runs refutation tests with 100 simulations each.

---

## Results

**Average Treatment Effect on the Treated (ATT): +0.1164 log points, equivalent to `exp(0.1164) − 1 ≈ +12.34%`.**

### Refutation Tests

| Test | Original Effect | New Effect | p-value | Result |
| :--- | :---: | :---: | :---: | :---: |
| Placebo treatment (permute) | 0.1164 | 0.0003 | 0.90 | Pass: effect collapses to ~0 |
| Random common cause | 0.1164 | 0.1164 | 0.88 | Pass: estimate unchanged |
| Data subset (80%) | 0.1164 | 0.1154 | 0.92 | Pass: robust to resampling |

### Figures

| Figure | File |
| :--- | :--- |
| GWh and implied price trends | `reports/figures/01_edesur_gwh_and_price_trends.png` |
| Parallel trends check | `reports/figures/02_parallel_trends_check.png` |

---

## Data Quality Findings

1. **August 2025 reporting restructure.** EDESUR introduced `Zona Santo Domingo`, drawing billing from both Zone 1 (Distrito) and Zone 2 (San Cristóbal). Left unaddressed, this creates an artificial discontinuity (345.26 GWh in Jul → 366.52 GWh in Aug → 386.77 GWh in Sep 2025). Merging both into `Zone 1+2 - Metro` removes it.
2. **March 2020 anomaly (Zone 3 – Baní).** The implied price dropped to 5.38 RD$/kWh versus 7.29 RD$/kWh in April 2020, coinciding with the onset of COVID-19 lockdowns. The observation is flagged as `is_outlier_2020_03` for sensitivity checks.

---

## Limitations

- **Identification assumption.** A causal reading requires that no unobserved, zone-specific shock coincided with the 2022–2026 post-period (e.g., differential population growth, commercial expansion, grid modernization, or changes in loss-reduction and collection efforts in Baní, San Juan, or Barahona).
- **Outcome definition.** The outcome is *billed* energy, not consumption or demand. Changes may reflect shifts in metering, billing coverage, or non-technical loss recovery in addition to behavioral demand response.
- **Single control unit.** The control group is one merged metropolitan zone, which limits the credibility of parallel trends and the precision of inference.
- **Refutation scope.** Passing placebo, random-common-cause, and subset tests supports internal consistency but does not by itself validate the parallel trends assumption.

---

## Repository Structure

```text
edesur-causal-inference/
├── data/
│   ├── raw/
│   │   └── edesur-datos-abiertos-facturacion-rd-mm-gwh-2026-11.csv
│   └── processed/
│       ├── edesur_panel_harmonized.csv      # 5 zones × 119 months (595 rows)
│       └── edesur_panel_causal_4z.csv       # 4 zones × 119 months (476 rows)
├── notebooks/
│   ├── 01_eda_harmonization.ipynb           # Cleaning, zone mapping, anomaly checks
│   ├── 02_dag_and_did_analysis.ipynb        # Parallel trends & TWFE DiD estimation
│   └── 03_refutation_tests_dowhy.ipynb      # DoWhy identification & refutation
├── reports/
│   └── figures/
├── src/
│   ├── __init__.py
│   ├── data_loader.py                       # CSV ingestion & zone harmonization
│   ├── features.py                          # Implied price, logs, YoY features
│   └── causal_models.py                     # Causal modeling utilities
├── requirements.txt
└── README.md
```

---

## Reproducibility

```bash
# 1. Clone and enter the repository
git clone https://github.com/Toki-prog/edesur-causal-inference.git
git push -u origin main
cd edesur-causal-inference

# 2. (Recommended) Create an isolated environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

Run the notebooks in order:

1. `notebooks/01_eda_harmonization.ipynb`
2. `notebooks/02_dag_and_did_analysis.ipynb`
3. `notebooks/03_refutation_tests_dowhy.ipynb`

---

## Data Source & License

Raw data is published by EDESUR Dominicana through the Dominican Republic Open Data Portal ([datos.gob.do](https://datos.gob.do/dataset/edesur-facturacion-rd-mm-gwh)) and is subject to the portal's terms of use. Code in this repository is released under the **MIT** license (see [`LICENSE`](LICENSE)).

## Author

**Juan Antonio Perez Crespo** · [LinkedIn](https://www.linkedin.com/in/juan-perez-ai/) · [GitHub](https://github.com/Toki-prog)
