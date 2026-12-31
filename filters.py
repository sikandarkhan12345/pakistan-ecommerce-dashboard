"""Data loading, cleaning and filtering."""
from pathlib import Path
import numpy as np
import pandas as pd

USE = ["item_id", "status", "created_at", "sku", "price", "qty_ordered", "increment_id",
       "category_name_1", "discount_amount", "payment_method", "Customer ID"]
STATUS = {"complete": "Completed", "received": "Completed", "paid": "Completed", "closed": "Completed",
          "cod": "Completed", "canceled": "Cancelled", "order_refunded": "Refunded", "refund": "Refunded"}

def load_data():
    path = next(p for p in Path(__file__).parent.joinpath("data").iterdir() if p.suffix in (".zip", ".csv"))
    df = pd.read_csv(path, usecols=lambda c: c.strip() in USE, low_memory=False)
    df = df.dropna(how="all").replace(r"\N", np.nan).drop_duplicates()
    df = df.rename(columns={"category_name_1": "category", "Customer ID": "customer_id"})
    df["created_at"] = pd.to_datetime(df["created_at"], format="%m/%d/%Y", errors="coerce")
    df = df.dropna(subset=["created_at"])
    df["status_group"] = df["status"].map(STATUS).fillna("Other")
    for col in ["category", "payment_method", "sku"]:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()
    df["discount_amount"] = df["discount_amount"].clip(lower=0)
    df["revenue"] = (df["price"] * df["qty_ordered"] - df["discount_amount"]).clip(lower=0)
    df["month"] = df["created_at"].dt.month
    for col in ["category", "payment_method", "status_group", "status"]:
        df[col] = df[col].astype("category")
    return df.drop(columns=["increment_id"])

def apply_filters(df, dates, category, payments, statuses, prices, search):
    """Empty selections mean 'no filter'."""
    mask = df["created_at"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[-1]))
    mask &= df["price"].between(*prices)
    for col, chosen in [("category", category), ("payment_method", payments), ("status_group", statuses)]:
        if chosen:
            mask &= df[col].isin(chosen)
    if search:
        mask &= df["sku"].str.contains(search, case=False, regex=False)
    return df[mask]
