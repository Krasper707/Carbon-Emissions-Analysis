
# Global CO₂ Emissions & Economic Decoupling (1990–2025)

An interactive **Marimo + Plotly** data analysis dashboard examining whether economic growth is truly decoupling from carbon emissions—or whether rich nations appear greener by offshoring heavy industry.

**Dataset:** [Our World in Data / Global Carbon Project](https://ourworldindata.org/datasets/emissions/owid-co2) (`owid_co2.csv`, updated Nov 2026)

![Global CO2 Map](screenshots/world_map.png)
---

## Visual Highlights

### 1. Economic Growth vs. Carbon Footprint (1990 → 2022)
India grew **3.6× richer** per person while keeping per-capita emissions low (`~0.7 t → 1.98 t`), China surged diagonally (`71%` coal), and the US got richer while cutting per-capita CO₂ (`>20 t → 14.8 t`).

| 1990 | 2022 |
| :---: | :---: |
| ![Wealth vs CO2 1990](screenshots/wealth_vs_co2_1990.png) | ![Wealth vs CO2 2022](screenshots/wealth_vs_co2_2022.png) |

### 2. Coal Phase-Out vs. Industrial Growth (1990–2025)
The UK eliminated coal nearly to **zero** (`~4 Mt`), halving domestic emissions—while India's post-2020 growth remains coal- and oil-led.

| United Kingdom | India |
| :---: | :---: |
| ![UK Fuel Mix](screenshots/fuel_mix_uk.png) | ![India Fuel Mix](screenshots/fuel_mix_india.png) |

### 3. The Offshoring Reality Check (2024)
Counting traded goods shows post-industrial economies are major net carbon importers (**UK `+56%`**, **France `+52%`**, **Italy `+40%`**, **Germany `+32%`**), while manufacturing hubs absorb negative net balances (**Vietnam `-29%`**, **India `-16%`**, **China `-12%`**).

![Net Imported vs Exported CO2 2024](screenshots/net_trade_co2_2024.png)

---

## Key Findings

* **Extreme Concentration vs. Per-Capita Gap (2025):** The top 15 emitters produce **~78%** of national CO₂. India ranks **#3** globally (`3,203 Mt`), yet emits only **`1.98 t` per person** (2022)—less than half of the UK (`4.55 t`) and ~1/7th of the US (`14.83 t`).
* **Wealth ≠ High Emissions:** At comparable high incomes (`$38k–$60k` GDP/capita), European economies emit **`4–5 t`** per person while the US sits at **`14.8 t`** and Gulf petro-states reach `20–36 t`.
* **Shifting Global Coal Reliance:** The US cut coal by **>60%** post-2007 (partly offset by natural gas); China (`~12.3–12.4k Mt`) shows early plateauing in `2023–2025`.

---

## Data Cleaning & Audit Highlights

* Removed `32` regional/income aggregates (`World`, `Asia`, `OECD`, etc.) from `56,269` raw rows; retained **Kosovo** (`1994–2025` modern series) and scoped primary analysis to **`1990–2025`** (`214–221` countries).
* Reconciled 2025 country totals within **3.2%** (`1,239.5 Mt`) of `World` (`38,995.1 Mt`), matching international aviation and shipping bunkers.
* Verified fuel-split accounting (`coal + oil + gas + cement + flaring + other_industry = co2`) across **99.99%** of rows; avoided distorting 2025 data by respecting column-specific horizons (`CO₂: 2025`, `Trade CO₂: 2024`, `GDP: 2022`).

---

## Run Locally

```bash
pip install -r requirements.txt
marimo run co2_cleaning.py
```

**Tech Stack:** Python · Pandas · Plotly · Marimo
