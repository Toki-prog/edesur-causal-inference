from pathlib import Path
import pandas as pd

MONTH_MAP = {
    "Enero": 1,
    "Febrero": 2,
    "Marzo": 3,
    "Abril": 4,
    "Mayo": 5,
    "Junio": 6,
    "Julio": 7,
    "Agosto": 8,
    "Septiembre": 9,
    "Octubre": 10,
    "Noviembre": 11,
    "Diciembre": 12.
}

ZONE_MAP = {
    "Zona 1 - Distrito": "Zone 1 - Distrito",
    "Zona Distrito": "Zone 1 - Distrito",
    "Zona Santo Domingo": "Zone 1 - Distrito",
    "Zona 2 - San Cristóbal": "Zone 2 - San Cristobal",
    "Zona San Cristobal": "Zone 2 - San Cristobal",
    "Zona 3 - Baní": "Zone 3 - Bani",
    "Zona Bani": "Zone 3 - Bani",
    "Zona 4 - San Juan": "Zone 4 - San Juan",
    "Zona San Juan": "Zone 4 - San Juan",
    "Zona 5 - Barahona": "Zone 5 - Barahona",
    "Zona Barahona": "Zone 5 - Barahona",
}

def load_and_harmonize_edesur(raw_path: str | Path) -> pd.DataFrame:
    """Load the EDESUR billing CSV, parse dates, and harmonize zones into a balanced panel"""
    df = pd.read_csv(raw_path, encoding='latin-1')


    # Strip whitespace from column names and string fields
    df.columns = [c.strip() for c in df.columns]
    df["ZONA"] = df["ZONA"].str.strip()
    df['MES'] = df["MES"].str.strip()


    # Build monthly date column
    df["month"] = df["MES"].map(MONTH_MAP)
    if df['month'].isna().any():
        bad_months = df.loc[df['month'].isna(), "MES"].unique()
        raise ValueError(f"Unrecognized month names: {bad_months}")

    df["date"] = pd.to_datetime(
        dict(year=df['AÑO'], month=df['month'], day=1)
    )

    # Harmonize zones
    df['zone'] = df['ZONA'].map(ZONE_MAP)
    if df['zone'].isna().any():
        bad_zones = df.loc[df['zone'].isna(), "ZONA"].unique()
        raise ValueError(f"Unrecognized zones names: {bad_zones}")

    # Aggregate into a balanced paned
    panel = (
        df.groupby(["date", 'AÑO', "month", 'zone'], as_index=False)[
            ["FACTURACION (RD$ MM)", "FACTURACION (GWH)"]
        ]
        .sum()
        .rename(
            columns= {
                'AÑO': "year",
                'FACTURACION (RD$ MM)': "billing_rd_mm",
                "FACTURACION (GWH)": "billing_gwh",
            }
        )
        .sort_values(["zone", 'date'])
        .reset_index(drop=True)
    )

    return panel