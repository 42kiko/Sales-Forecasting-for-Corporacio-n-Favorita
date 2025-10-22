import pandas as pd
from pathlib import Path


def printDf(df: pd.DataFrame, name: str):
    return display(name, df.head(100))

def load_df(name: str) -> pd.DataFrame:
    """
    Lädt {name}.parquet aus dem aktuellen Ordner, falls vorhanden.
    Sonst lädt ../data/{name}.csv, parst ggf. 'date', cached als {name}.parquet und gibt den DF zurück.
    """
    p = Path(f"{name}.parquet")
    if p.exists():
        return pd.read_parquet(p)

    c = Path("../data/") /f"{name}.csv"
    if not c.exists():
        raise FileNotFoundError(f"Fehlt: {c} (CSV) und {p} (Parquet)")

    has_date = "date" in pd.read_csv(c, nrows=0).columns
    df = pd.read_csv(c, parse_dates=["date"] if has_date else None)
    df.to_parquet(p, index=False, compression="zstd")
    return df

def join_all(train, stores, items, transactions, oil, holidays) -> pd.DataFrame:
    """
    Lädt alle Favorita-Datasets und merged sie LEFT auf train.
    """

    # Reihenfolge der Joins ist wichtig: zuerst store/item, dann zeitabhängige DFs
    df = train.merge(stores, on="store_nbr", how="left")
    df = df.merge(items, on="item_nbr", how="left")
    df = df.merge(transactions, on=["date", "store_nbr"], how="left")
    df = df.merge(oil, on="date", how="left")
    df = df.merge(holidays, on="date", how="left")

    return df