import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import pandas as pd
    import numpy as np
    import marimo as mo
    mo._runtime.context.get_context().marimo_config.runtime.output_max_bytes = 10_000_000_000
    mo._runtime.context.get_context().marimo_config.runtime.std_stream_max_bytes = 10_000_000_000

    return mo, pd


@app.cell
def _(pd):
    data=pd.read_csv(r"owid_co2.csv")
    data.head()
    return (data,)


@app.cell
def _(data):
    data.shape


@app.cell
def _(data):
    data.info()


@app.cell
def _(data):
    print("Latest Year: ", data['year'].max() , "Earliest Year: ",data['year'].min())


@app.cell
def _(data):
    co2_available=data[~data['co2'].isna()]
    print("Latest Year: ", co2_available['year'].max() , "Earliest Year: ",co2_available['year'].min())
    return (co2_available,)


@app.cell
def _(co2_available):
    co2_available.sort_values(by='co2',ascending=False).head(15)


@app.cell
def _(co2_available):
    co2_available[co2_available['iso_code'].isna()]['country'].unique()


@app.cell
def _(data):
    non_null_iso = data[data["iso_code"].notna()]
    non_null_iso[non_null_iso["iso_code"].str.len() != 3][["country", "iso_code"]].drop_duplicates()


@app.cell
def _(data):
    data[data["year"] >= 2010].groupby("year")["gdp"].agg(["count", "size"])


@app.cell
def _(data):
    len(data[data["country"] == "Kosovo"]["year"].between(1900,2025))


@app.cell
def _(co2_available):
    co2_available[co2_available["country"] == "Kosovo"]["year"].unique()


@app.cell
def _(data):
    is_country = data["iso_code"].notna() | (data["country"] == "Kosovo")
    has_co2 = data["co2"].notna()

    countries_df = data[is_country & has_co2].copy()
    return (countries_df,)


@app.cell
def _(countries_df, data):
    print("Original Shape: ",data.shape,"CountriesDF Shape: ",countries_df.shape)


@app.cell
def _(countries_df):
    #Timeline sparsity: How many countries exist in countries_df for the years 1850, 1950, 1990, and 2025?
    countries_df[countries_df['year'].isin([1850,1950,1990,2025])].groupby("year")["country"].count()


@app.cell
def _(countries_df):
    top15 = (
        countries_df[countries_df['year'] == 2025]
        .sort_values(by='co2', ascending=False)
        .head(15)['co2']
        .sum()
    )
    return (top15,)


@app.cell
def _(countries_df):
    total=countries_df[countries_df["year"] == 2025]["co2"].sum()
    return (total,)


@app.cell
def _(top15, total):
    total-top15


@app.cell
def _(countries_df):
    38995.105 - countries_df[countries_df["year"] == 2025]["co2"].sum()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### The Top 15 countries alone account for ~78% of all national emissions, while the other ~206 countries share the remaining 22%!
    """)


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Trimming data according to the timeline we need rn
    """)


@app.cell
def _(countries_df):
    cols = [
        "country", "iso_code", "year", "population",
        "co2", "co2_per_capita",
        "gdp",
        "coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2", "other_industry_co2",
        "consumption_co2", "consumption_co2_per_capita", "trade_co2",
    ]

    modern_df = countries_df[countries_df["year"] >= 1990][cols].copy()
    modern_df.shape
    return (modern_df,)


@app.cell
def _(modern_df):
    missing_pct = (modern_df.isna().mean() * 100).round(2).sort_values(ascending=False)
    print("Missing % per column:\n", missing_pct)

    cons_years = modern_df.dropna(subset=["consumption_co2"])["year"]
    print("\nconsumption_co2 years:", cons_years.min(), "to", cons_years.max())
    print("\nCountries with consumption_co2 (2020+):")
    print(modern_df[modern_df["year"] >= 2020].groupby("year")["consumption_co2"].count())
    return (missing_pct,)


@app.cell
def _(modern_df):
    fuel_cols = ["coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2", "other_industry_co2"]
    india_2025 = modern_df[(modern_df["country"] == "India") & (modern_df["year"] == 2025)]

    fuel_sum = india_2025[fuel_cols].fillna(0).sum(axis=1).iloc[0]
    total_co2 = india_2025["co2"].iloc[0]

    print(india_2025[["co2"] + fuel_cols].T)
    print(f"\nFuel sum: {fuel_sum:.3f}  |  Reported co2: {total_co2:.3f}")
    return (fuel_cols,)


@app.cell
def _(fuel_cols, missing_pct, modern_df):
    print(missing_pct.to_string())

    print("\nMissing population countries:", modern_df[modern_df["population"].isna()]["country"].unique())

    # Check fuel accounting across the whole modern_df
    fuel_sum_all = modern_df[fuel_cols].fillna(0).sum(axis=1)
    mismatch = modern_df[(fuel_sum_all - modern_df["co2"]).abs() > 1]
    print("\nRows where fuel sum != co2:", len(mismatch))
    return (mismatch,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Missing population & co2_per_capita (0.86%) came from 2 entries: Antarctica and Christmas Island.

    Fuel accounting across 1990–2025 matches co2 on every row except 1.

    That proves NaN in the 6 fuel columns genuinely means 0 (not missing reporting)—so filling fuel_cols with 0 is actually justified by data, not guesswork.
    """)


@app.cell
def _(fuel_cols, mismatch):
    mismatch[["country", "year", "co2"] + fuel_cols]


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Kuwait has this mismatch due to the Gulf War oil fires anomaly
    """)


@app.cell
def _(modern_df):
    modern_df.duplicated(subset=["country", "year"]).sum()


@app.cell
def _(modern_df):
    (modern_df["co2"] < 0).sum()


@app.cell
def _(fuel_cols, modern_df):
    clean_df = modern_df.copy()

    # Fill missing fuel breakdowns with 0 (verified across 99.99% of rows)
    clean_df[fuel_cols] = clean_df[fuel_cols].fillna(0)

    safe_pop = clean_df["population"].replace(0, float("nan"))
    safe_co2 = clean_df["co2"].replace(0, float("nan"))

    clean_df["gdp_per_capita"] = clean_df["gdp"] / safe_pop
    clean_df["coal_share_pct"] = (clean_df["coal_co2"] / safe_co2) * 100
    clean_df["imported_co2_pct"] = (clean_df["trade_co2"] / safe_co2) * 100
    return (clean_df,)


@app.cell
def _(clean_df):
    sample_countries = ["India", "China", "United States", "United Kingdom"]

    clean_df[
        (clean_df["year"] == 2022) & (clean_df["country"].isin(sample_countries))
    ][["country", "co2", "co2_per_capita", "gdp_per_capita", "coal_share_pct", "imported_co2_pct"]].round(2)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Chart
    """)


@app.cell
def _(mo):
    import plotly.express as px

    year_slider = mo.ui.slider(start=1990, stop=2025, value=2025, label="Select Year")
    metric_picker = mo.ui.radio(options=["co2_per_capita", "co2"], value="co2_per_capita", label="Map Metric")

    mo.hstack([year_slider, metric_picker])
    return metric_picker, px, year_slider


@app.cell
def _(clean_df, metric_picker, px, year_slider):
    map_df = clean_df[clean_df["year"] == year_slider.value]

    fig_map = px.choropleth(
        map_df,
        locations="iso_code",
        color=metric_picker.value,
        hover_name="country",
        hover_data={
            "iso_code": False,
            "co2": ":,.1f",
            "co2_per_capita": ":.2f",
            "population": ":,.0f",
            "coal_share_pct": ":.1f",
        },
        color_continuous_scale="YlOrRd",
        projection="natural earth",
        title=f"Global {metric_picker.value} in {year_slider.value}",
    )
    fig_map.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=500)

    fig_map


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Plotly's built-in world map doesn't even draw a separate Kosovo polygon by default (and our Kosovo row has iso_code = NaN), so it gets absorbed/skipped by neighboring borders
    """)


@app.cell
def _(clean_df, px, year_slider):
    gdp_year = min(year_slider.value, 2022)
    gdp_df = (
        clean_df[clean_df["year"] == gdp_year]
        .dropna(subset=["gdp_per_capita", "co2_per_capita", "population"])
    )

    fig_scatter = px.scatter(
        gdp_df,
        x="gdp_per_capita",
        y="co2_per_capita",
        size="population",
        size_max=50,
        color="coal_share_pct",
        color_continuous_scale="YlOrRd",
        log_x=True,
        hover_name="country",
        hover_data={
            "gdp_per_capita": ":$,.0f",
            "co2_per_capita": ":.2f",
            "population": ":,.0f",
            "coal_share_pct": ":.1f",
        },
        title=f"Wealth vs. CO₂ per Capita ({gdp_year}) — Colored by Coal Share %",
        labels={
            "gdp_per_capita": "GDP per Capita (USD, log scale)",
            "co2_per_capita": "CO₂ per Capita (tonnes)",
            "coal_share_pct": "Coal Share %",
        },
    )
    fig_scatter.update_layout(height=520)

    fig_scatter


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    India (left giant bubble): Got 3.6× richer (~$2k → $ 7.3k) while barely moving up the Y-axis (~0.7 t → 2.0 t), staying dark red (coal-heavy).

    China (right giant bubble): Rocketed diagonally (~$2.9k → $18.9k AND 2.2 t → 8.2 t), staying dark red (71% coal).

    USA (big bubble at top-right): Got richer ($36k →  $57k) while dropping down (20 t → 14.8 t) and turning lighter yellow-orange (less coal).


    Rich cluster at $ 40k –$ 60k: Notice those pale-yellow European bubbles sitting way down at 4–5 t per person, while the US sits at 15 t and a tiny dot (Qatar) sits at 36 t! That answers Q2: wealth doesn't force high emissions—energy & lifestyle choices do.
    """)


@app.cell
def _(clean_df, mo):
    country_list = sorted(clean_df["country"].unique())
    country_picker = mo.ui.dropdown(
        options=country_list,
        value="India",
        label="Focus Country (Fuel Mix)",
        searchable=True,
    )
    country_picker
    return (country_picker,)


@app.cell
def _(clean_df, country_picker, fuel_cols, px):
    country_df = clean_df[clean_df["country"] == country_picker.value].sort_values("year")

    fuel_long = country_df.melt(
        id_vars="year",
        value_vars=fuel_cols,
        var_name="Fuel",
        value_name="CO2_Mt",
    )
    fuel_long["Fuel"] = (
        fuel_long["Fuel"]
        .str.replace("_co2", "", regex=False)
        .str.replace("_", " ")
        .str.title()
    )

    fig_fuel = px.area(
        fuel_long,
        x="year",
        y="CO2_Mt",
        color="Fuel",
        title=f"{country_picker.value}: CO₂ Emissions by Fuel Source (1990–2025)",
        labels={"year": "Year", "CO2_Mt": "CO₂ (Million tonnes)"},
        color_discrete_map={
            "Coal": "#374151",
            "Oil": "#D97706",
            "Gas": "#2563EB",
            "Cement": "#9CA3AF",
            "Flaring": "#DC2626",
            "Other Industry": "#7C3AED",
        },
    )
    fig_fuel.update_layout(hovermode="x unified", height=450)

    fig_fuel


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    USA (1990–2025): Coal collapsed by >60% after 2007 (gray band), replaced heavily by Gas (blue band) while Oil (transport) barely budged. Total CO₂ peaked around 2007 and drifted down.

    UK (1990–2025): Coal literally shrank down to almost zero (~4 Mt) by 2025, cutting total UK domestic CO₂ roughly in half since 1990.

    China (1990–2025): Huge coal-powered explosion from 2002–2011, and notice the far right (2023–2025)—China's curve is finally starting
    to flatten/plateau around 12,300–12,400 Mt.

    India (1990–2025): Clear 2020 COVID dip, then strong post-2020 growth led by Coal and Oil (plus steady growth in Cement).
    Chart #4: The Offshoring Reality Check (Q4)
    """)


@app.cell
def _(clean_df, px, year_slider):
    cons_year = min(year_slider.value, 2024)

    cons_df = (
        clean_df[clean_df["year"] == cons_year]
        .dropna(subset=["consumption_co2", "imported_co2_pct"])
        .nlargest(25, "co2")
        .sort_values("imported_co2_pct", ascending=True)
        .copy()
    )

    cons_df["Trade_Role"] = cons_df["imported_co2_pct"].apply(
        lambda x: "Net Carbon Importer (+)" if x > 0 else "Net Carbon Exporter (-)"
    )

    fig_trade = px.bar(
        cons_df,
        x="imported_co2_pct",
        y="country",
        orientation="h",
        color="Trade_Role",
        color_discrete_map={
            "Net Carbon Importer (+)": "#DC2626",
            "Net Carbon Exporter (-)": "#2563EB",
        },
        hover_data={
            "Trade_Role": False,
            "co2": ":,.1f",
            "consumption_co2": ":,.1f",
            "trade_co2": ":+,.1f",
            "imported_co2_pct": ":+.1f",
        },
        title=f"Net Imported vs. Exported CO₂ (% of Domestic Emissions, {cons_year})",
        labels={
            "imported_co2_pct": "Net Imported CO₂ (%)",
            "country": "",
            "co2": "Domestic CO₂ (Mt)",
            "consumption_co2": "Consumption CO₂ (Mt)",
            "trade_co2": "Net Traded CO₂ (Mt)",
        },
    )
    fig_trade.add_vline(x=0, line_color="black", line_width=1)
    fig_trade.update_layout(height=620, legend_title_text="")

    fig_trade


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Top Net Carbon Importers (Red): United Kingdom (+56%), France (+52%), Italy (+40%), Germany (+32%) — followed by Mexico, Japan, South Korea, and the US (+11%).

    Top Net Carbon Exporters (Blue): Vietnam (-29%), South Africa (-25%), Kazakhstan (-23%), Russia (-18%), India (-16%), China (-12%).

    UK cut domestic coal to ~zero and halved territorial CO₂ since 1990—but adds +56% back when you count imported goods! Meanwhile, India and China take part of the carbon blame for manufacturing goods consumed in Europe and the US.
    """)


@app.cell
def _(clean_df, mo, year_slider):
    kpi_df = clean_df[clean_df["year"] == year_slider.value]
    total_mt = kpi_df["co2"].sum()
    avg_pc = (total_mt * 1e6) / kpi_df["population"].sum()
    top_country = kpi_df.loc[kpi_df["co2"].idxmax(), "country"]

    mo.hstack([
        mo.stat(
            value=f"{total_mt:,.0f} Mt",
            label=f"National CO₂ Total ({year_slider.value})",
            caption="Excludes aviation & shipping",
            bordered=True,
        ),
        mo.stat(
            value=f"{avg_pc:.2f} t",
            label="Global Avg CO₂ / Person",
            caption="Population-weighted",
            bordered=True,
        ),
        mo.stat(
            value=top_country,
            label="Top Emitter",
            caption=f"{kpi_df['co2'].max():,.0f} Mt",
            bordered=True,
        ),
    ], widths="equal")


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Global CO₂ Emissions & Economic Decoupling (1990–2025)

    ## Executive Summary
    Using the **Our World in Data / Global Carbon Project** dataset (`owid_co2.csv`, updated Nov 2026), this analysis evaluates whether economic growth is genuinely decoupling from carbon emissions—or whether apparent climate progress in wealthy nations is partly driven by offshoring heavy industry.

    ---

    ## Key Findings

    ### 1. Volume vs. Per-Capita Footprint (2025)
    * **Extreme concentration:** The **Top 15 emitting countries** generate **~78%** of all national CO₂ (`~29,314 Mt`), while the remaining ~206 nations share just **22%** (`8,442 Mt`).
    * **Total volume hides individual impact:** India ranks **#3 globally** in total emissions (`3,203 Mt` in 2025), yet emits less than half as much **per person** (`1.98 t` in 2022) as the UK (`4.55 t`) and ~1/7th as much as the US (`14.83 t`).
    * *Analytical takeaway:* Linear world maps of total `co2` are visually dominated by China (`~12,000+ Mt`), obscuring major #3/#4 emitters until paired with `co2_per_capita` views.

    ### 2. Wealth vs. Emissions: Decoupling Is Possible (1990–2022)
    * **High income does not force high emissions:** At comparable wealth levels (`$38k–$60k` GDP/capita in 2022), European economies emit **`4–5 t`** per person (e.g., UK: `4.55 t` at `$38,358`), compared to **`14.83 t`** in the US (`$57,075`) and `20–36 t` in Gulf petro-states.
    * **Divergent growth paths (1990 → 2022):**
      * **India:** Grew **~3.6× richer per person** (to `$7,350`) while keeping per-capita emissions low (`~0.7 t → 1.98 t`), though heavily coal-reliant (`65.8%`).
      * **China:** Surged diagonally to `$18,921` per person and `8.21 t` CO₂/capita, remaining `71.0%` coal-based.
      * **United States:** Grew richer (`~$36k → $57k`) while cutting per-capita emissions (`>20 t → 14.83 t`).

    ### 3. The Fuel Mix Transition (1990–2025)
    * **United Kingdom:** Cut coal nearly to **zero** (`~250 Mt` in 1990 → `~4 Mt` in 2025), roughly halving domestic emissions (`~600 Mt → ~315 Mt`).
    * **United States:** Coal dropped by **>60%** after its `2007` peak (`~2,150 Mt → ~750 Mt`), partly replaced by **Natural Gas** (`~1,000 Mt → ~1,800 Mt`), bringing total emissions down from `~6,100 Mt` to `~5,000 Mt`.
    * **China & India:** China's rapid coal-led surge (`2002–2011`) shows early signs of **plateauing** in `2023–2025` (`~12,300–12,400 Mt`). India dipped briefly in `2020` before climbing to **`3,203.4 Mt`** in `2025`, led by **Coal (`2,132.6 Mt`)**, **Oil (`724.7 Mt`)**, and **Cement (`204.4 Mt`)**.

    ### 4. Production vs. Consumption: The Offshoring Reality (2024)
    * **Rich nations import carbon:** Among the Top 25 emitters in 2024, the **UK (`+56%`)**, **France (`+52%`)**, **Italy (`+40%`)**, and **Germany (`+32%`)** consume far more CO₂ than they emit domestically (US: `+11%`).
    * **Manufacturing hubs absorb the blame:** Export-driven economies report negative net traded CO₂—**Vietnam (`-29%`)**, **South Africa (`-25%`)**, **Kazakhstan (`-23%`)**, **Russia (`-18%`)**, **India (`-16%`)**, and **China (`-12%`)**.
    * *Conclusion:* Counting only domestic emissions overstates decarbonization in post-industrial economies.

    ---

    ## Data Quality & Methodology Notes
    * **Entity & Scope Cleaning:** Removed `32` regional/income aggregates (`World`, `Asia`, `OECD`, etc.) from `56,269` raw rows; intentionally retained **Kosovo** (`1994–2025` continuous modern series). Scoped primary analysis to **`1990–2025`** (when reporting coverage jumped from `34` countries in 1850 to `214–221` nations).
    * **Reconciliation:** 2025 national CO₂ totals reconciled within **3.2%** (`1,239.5 Mt`) of `World` (`38,995.1 Mt`), accounted for by international aviation and shipping bunkers.
    * **Fuel Validation:** Verified `coal + oil + gas + cement + flaring + other_industry = co2` across **99.99%** of `1990–2025` rows (only 1 outlier: Kuwait `1991`), justifying zero-fill for missing fuel splits.
    * **Reporting Lag Handling:** Preserved full `2025` emissions data without imputation by respecting column-specific horizons (`CO₂/Fuels: 2025`, `Consumption CO₂: 2024`, `GDP: 2022`).
    """)


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
