# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "fastexcel==0.21.0",
#     "google-cloud-storage==3.13.1",
#     "pandas==3.0.2",
#     "protobuf==7.36.0",
#     "pyarrow==25.0.1",
# ]
# ///

import marimo

__generated_with = "0.24.0"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import polars as pl
    import plotly.express as px
    from pathlib import Path

    return Path, mo, pd, pl, px


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    1. Download the daily max temperature information for all three cities from open-meteo.com, and put them into a single Pandas data frame. The index should be the dates as datetime values. Create a line plot showing the annual mean for the max temperature in each city.
    """)
    return


@app.cell
def _(Path):
    directory= Path('/marimo/')
    return (directory,)


@app.cell
def _(directory, pl):
    df = (
        pl.concat(
            [
                pl.read_csv(one_file, skip_rows=3)
                .with_columns(
                    pl.lit(
                        one_file.stem.split("-", 2)[-1]
                    ).alias("city")
                )
                for one_file in directory.glob("*.csv")
            ]
        )
        .with_columns(
            pl.col("time").str.to_datetime()
        )
    )
    return (df,)


@app.cell
def _(df):
    df.sample(5)
    return


@app.cell
def _(df, pl, px):
    (
        df
        .sort('time', descending=False)
        .group_by_dynamic(
            'time',
            every='1y',
            group_by='city'
        )
        .agg(
            pl.col('temperature_2m_max (°C)').mean().round(2).alias('mean_temp')
        )
        .pipe(px.line, x='time', y= 'mean_temp', color='city', labels={'time': 'Year', 'mean_temp': 'Max Mean Temp', 'city': 'City'},
             title="Maximum Mean Temperature: Parma, Reggio Emilia and Reggio Calabria",
             template='plotly_white')
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    2. Calculate the mean of each city's max temperatures in each decade. Have the temperatures changed over time? Create a bar plot showing the mean of these max temps for each decade. Repeat these queries, but only between the months of April and October; does that make any difference? Do the cities' temperatures seem to have changed to a similar degree?
    """)
    return


@app.cell
def _(df, pl, px):
    (
        df
        .sort('time', descending=False)
        .group_by_dynamic(
            'time',
            every='10y',
            group_by='city'
        )
        .agg(
            pl.col('temperature_2m_max (°C)').mean().round(2).alias('mean_temp')
        )
        .pipe(px.bar, x='time', y='mean_temp', color='city', barmode='group', 
                 labels={'time': 'Decades', 'mean_temp': 'Max Mean Temp','city': 'City'},
                 title="Maximum Mean Temperature per decade: Parma, Reggio Emilia and Reggio Calabria",
                 template= 'plotly_white')
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    3. Read the Italian milk-production data into a Pandas data frame. The index should contain datetime values, and there should be a single column, ktonnes_of_milk (i.e., thousands of tonnes of milk) with float values. Draw a line plot showing the quantity of milk produced over time, looking at the total per year. Then draw a line plot showing the quantity of milk produced in April of each year.
    """)
    return


@app.cell
def _(pd, pl):
    milk_df = (
        pd.read_excel(
            "/marimo/bw-184-apro_mk_colm.xlsx",
            sheet_name="Sheet 1",
            skiprows=9,
            skipfooter=5,
        )
        .dropna(axis="columns", how="all")
        .loc[
            :,
            lambda df_:
                ~df_.columns.astype(str).str.startswith("Unnamed")
        ]
        .loc[lambda df_: df_["TIME"].eq("Italy")]
        .set_index("TIME")
        .T
        .reset_index(names="date")
        .rename(columns={"Italy": "milk_thousand_tonnes"})
        .assign(
            milk_thousand_tonnes=lambda df_:
                pd.to_numeric(
                    df_["milk_thousand_tonnes"],
                    errors="coerce",
                )
        )
        .pipe(pl.from_pandas)
        .with_columns(
            pl.col("date").str.to_date("%Y-%m"),
            pl.col("milk_thousand_tonnes").cast(pl.Float64),
        )
    )

    milk_df
    return (milk_df,)


@app.cell
def _(milk_df, pl, px):
    (
        milk_df
        .with_columns(
            year= pl.col('date').dt.year()
        )
        .group_by('year')
        .agg(
            pl.col('milk_thousand_tonnes').sum()
        )
        .sort('year', descending=False)
        .filter(
            pl.col('year') < 2026
        )    
        .pipe(px.line, x='year', y='milk_thousand_tonnes',
             labels={'milk_thosand_tonnes': 'Milk(Thousand Tonnes)', 'year': 'Year'},
             template='plotly_white', title="Milk Production over Time")
    )
    return


@app.cell
def _(milk_df, pl, px):
    (
        milk_df
        .filter(
            pl.col('date').dt.month() == 4
        )
        .group_by_dynamic(
            'date',
            every= '1y'
        )
        .agg(
            pl.col('milk_thousand_tonnes').sum()
        )
        .with_columns(
            year= pl.col('date').dt.year()
        )
        .pipe(px.line, x='year', y='milk_thousand_tonnes',
             title='Milk Production (000 Tonnes) every April',
             labels={'milk_thosand_tonnes': 'Milk(Thousand Tonnes)', 'year': 'Year'},
             template='plotly_white')
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    4. Is there a correlation, positive or negative, between milk production and the monthly mean of max temperatures in the three cities? Show it in numbers, and with a scatterplot. If milk production peaks in the spring, and hot weather peaks in the summer, can we read anything into the correlation?
    """)
    return


@app.cell
def _(df, pl):
    monthly_mean_temps= (
        df
        .sort('time', descending=False)
        .group_by_dynamic(
            'time',
            every='1m',
            group_by='city'
        )
        .agg(
            pl.col('temperature_2m_max (°C)').mean().round(2).alias('mean_temp')
        )
        .with_columns(
            date= pl.col('time').dt.date()
        )
        .drop('time')
    )
    return (monthly_mean_temps,)


@app.cell
def _(milk_df, monthly_mean_temps):
    temp_milk_joined= (
        monthly_mean_temps
        .join(milk_df, on='date', how='inner')
    )
    return (temp_milk_joined,)


@app.cell
def _(temp_milk_joined):
    temp_milk_joined.sample(3)
    return


@app.cell
def _(temp_milk_joined):
    (
        temp_milk_joined
        .sort('date', descending=False)
        .select('mean_temp', 'milk_thousand_tonnes')
        .drop_nulls()
        .corr()
    )
    return


@app.cell
def _(px, temp_milk_joined):
    (
        temp_milk_joined
        .sort('date', descending=False)
        .select('mean_temp', 'milk_thousand_tonnes', 'city')
        .drop_nulls()
        .pipe(px.scatter, x='mean_temp', y='milk_thousand_tonnes', color='city', trendline='ols',
             template='plotly_white')
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    5. Read the EU wholesale electricity data into a data frame, and keep only Italy. Make the Date column the index as a datetime. Do you see a strong correlation between the mean monthly electricity prices and the mean value for max temperatures over the years? Is any correlation meaningful here?
    """)
    return


@app.cell
def _(pl):
    electric= (
        pl
        .read_csv('/marimo/bw-184-euro-electricity.csv')
        .with_columns(
            pl.col('Date').str.to_date()
        )
        .sort('Date', descending=False)
        .rename({'Date': 'date'})
    )
    return (electric,)


@app.cell
def _(electric):
    electric.head(4)
    return


@app.cell
def _(electric, monthly_mean_temps, pl):
    (
        electric
        .filter(
            pl.col('Country') == 'Italy'
        )
        .join(monthly_mean_temps, on='date', how='inner')
        .sort('date', descending=False)
        .select('Price (EUR/MWhe)', 'mean_temp')
        .corr()
    )
    return


@app.cell
def _(electric, monthly_mean_temps, pl, px):
    (
        electric
        .filter(
            pl.col('Country') == 'Italy'
        )
        .join(monthly_mean_temps, on='date', how='inner')
        .sort('date', descending=False)
        .select('Price (EUR/MWhe)', 'mean_temp')
        .pipe(px.scatter, trendline='ols')
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    There is no significant
    correlation
    """)
    return


if __name__ == "__main__":
    app.run()
