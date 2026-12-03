from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE = Path(__file__).resolve().parent
OUT = BASE / "presentation_figures"
OUT.mkdir(exist_ok=True)

df = pd.read_excel(
    BASE / "Solar Panel Data Set.xlsx",
    sheet_name="Sheet1",
    header=6,
).dropna(subset=["Month", "Date"])

df["date"] = pd.to_datetime({
    "year": 2022,
    "month": df["Month"],
    "day": df["Date"],
})

df = df.rename(columns={
    "Inv-1": "inv1",
    "Inv-2": "inv2",
    "Main": "output",
    "PM2.5 (ug/m3)": "pm25",
    "PM10 (ug/m3)": "pm10",
    "Ghi": "ghi",
    "AirTemp": "temperature",
    "RelativeHumidity": "humidity",
    "WindSpeed10m": "wind",
})

columns = [
    "inv1", "inv2", "output", "pm25",
    "pm10", "ghi", "temperature", "humidity", "wind",
]

df[columns] = df[columns].apply(pd.to_numeric, errors="coerce")
df[columns] = df[columns].replace([np.inf, -np.inf], np.nan)
df = df.sort_values("date").reset_index(drop=True)

if df["date"].duplicated().any():
    raise ValueError("Duplicate dates found.")

missing_output = df[["inv1", "inv2", "output"]].isna().any(axis=1)
zero_both = df["inv1"].eq(0) & df["inv2"].eq(0)

sum_mismatch = (
    ~missing_output
    & (df["inv1"] + df["inv2"] - df["output"]).abs().gt(0.01)
)

missing_predictors = df[
    ["pm25", "ghi", "temperature"]
].isna().any(axis=1)

excluded = (
    missing_output | zero_both | sum_mismatch | missing_predictors
)

clean = df.loc[~excluded].copy()

calendar = pd.date_range("2022-01-01", "2022-12-31", freq="D")
daily = clean.set_index("date").reindex(calendar)
daily.index.name = "date"

plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "figure.titlesize": 15,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def plot_overview(specs, title, filename):
    fig, axes = plt.subplots(
        2, 2,
        figsize=(13, 7.5),
        sharex=True,
    )

    for ax, (column, heading, ylabel, color) in zip(
        axes.flat, specs
    ):
        ax.plot(
            daily.index,
            daily[column],
            color=color,
            linewidth=1,
            marker=".",
            markersize=3,
            alpha=0.85,
        )

        ax.set_title(heading, loc="left")
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)

        ax.xaxis.set_major_locator(
            mdates.MonthLocator(bymonth=[1, 3, 5, 7, 9, 11])
        )
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        ax.set_xlim(calendar[0], calendar[-1])

    for ax in axes[-1]:
        ax.set_xlabel("Month")

    fig.suptitle(title)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(
        OUT / filename,
        dpi=300,
        bbox_inches="tight",
    )


plot_overview(
    [
        ("output", "Total solar output", "kWh", "tab:blue"),
        ("ghi", "Global horizontal irradiance",
         "W/m²", "tab:orange"),
        ("temperature", "Air temperature", "°C", "tab:red"),
        ("humidity", "Relative humidity", "%", "tab:green"),
    ],
    "Solar Output and Weather | Jaipur, 2022",
    "solar_weather_overview.png",
)

plot_overview(
    [
        ("pm25", "PM2.5", "µg/m³", "tab:purple"),
        ("pm10", "PM10", "µg/m³", "tab:brown"),
        ("humidity", "Relative humidity", "%", "tab:green"),
        ("wind", "Wind speed at 10 m", "m/s", "tab:blue"),
    ],
    "Air Pollution and Weather | Jaipur, 2022",
    "air_quality_overview.png",
)

print(f"Observations: {len(clean)}")
print(f"Figures saved to: {OUT}")

plt.show()