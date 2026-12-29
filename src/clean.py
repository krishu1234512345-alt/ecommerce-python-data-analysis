"""Clean the raw Kaggle files into analysis-ready tables.

You do not need the raw files to run this project: a cleaned copy with no
customer names and no real order numbers is included in data/clean.
To rebuild that copy, put the Kaggle CSV files in data/raw and run
    python src/clean.py

Every cleaning decision is explained in a comment next to the code, so the
result can be audited line by line.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

# Spelling variants found in the raw "ship-state" column -> official name.
STATE_FIXES = {
    "NEW DELHI": "DELHI",
    "RAJSHTHAN": "RAJASTHAN", "RAJSTHAN": "RAJASTHAN", "RJ": "RAJASTHAN",
    "ORISSA": "ODISHA",
    "NL": "NAGALAND",
    "PB": "PUNJAB", "PUNJAB/MOHALI/ZIRAKPUR": "PUNJAB",
    "AR": "ARUNACHAL PRADESH",
    "PONDICHERRY": "PUDUCHERRY",
    "ANDAMAN & NICOBAR": "ANDAMAN AND NICOBAR ISLANDS",
    "JAMMU & KASHMIR": "JAMMU AND KASHMIR",
    "DADRA AND NAGAR": "DADRA AND NAGAR HAVELI AND DAMAN AND DIU",
    "APO": "UNKNOWN",
}

STATUS_GROUP = {
    "Cancelled": "Cancelled",
    "Shipped": "Shipped",
    "Shipping": "Shipped",
    "Shipped - Picked Up": "Shipped",
    "Shipped - Out for Delivery": "Shipped",
    "Shipped - Delivered to Buyer": "Delivered",
    "Shipped - Returned to Seller": "Returned",
    "Shipped - Returning to Seller": "Returned",
    "Shipped - Rejected by Buyer": "Returned",
    "Shipped - Lost in Transit": "Lost or damaged",
    "Shipped - Damaged": "Lost or damaged",
    "Pending": "Pending",
    "Pending - Waiting for Pick Up": "Pending",
}


def order_codes(order_ids: pd.Series) -> pd.Series:
    """Swap real Amazon order numbers for simple codes such as ORD_000001."""
    return pd.Series(pd.factorize(order_ids)[0] + 1, index=order_ids.index).map("ORD_{:06d}".format)


def clean_state(series: pd.Series) -> pd.Series:
    s = series.astype("string").str.strip().str.upper()
    return s.replace(STATE_FIXES).fillna("UNKNOWN").str.title().str.replace(" And ", " and ")


def clean_orders(path: Path) -> pd.DataFrame:
    """Amazon.in order lines: one row per product inside an order."""
    raw = pd.read_csv(path, low_memory=False)
    raw.columns = raw.columns.str.strip()  # "Sales Channel " has a trailing space

    unknown = set(raw["Status"].unique()) - set(STATUS_GROUP)
    if unknown:
        raise ValueError(f"New status values need a mapping: {unknown}")

    df = pd.DataFrame({
        "line_id": raw["index"],
        "order_key": order_codes(raw["Order ID"]),
        "order_date": pd.to_datetime(raw["Date"], format="%m-%d-%y"),
        "status": raw["Status"],
        "status_group": raw["Status"].map(STATUS_GROUP),
        "fulfilment": raw["Fulfilment"],
        "service_level": raw["ship-service-level"],
        "sku": raw["SKU"].str.strip(),
        "style": raw["Style"].str.strip(),
        "category": raw["Category"].str.strip().str.title(),
        "size": raw["Size"].str.strip(),
        "qty": raw["Qty"],
        # Missing amounts stay missing: 97% of them are cancelled orders, so
        # filling them with an average would invent revenue.
        "amount": raw["Amount"],
        "state": clean_state(raw["ship-state"]),
        "city": raw["ship-city"].astype("string").str.strip().str.title().fillna("Unknown"),
        "is_b2b": raw["B2B"].astype(bool),
        "has_promotion": raw["promotion-ids"].notna(),
    })
    df["is_cancelled"] = df["status_group"].eq("Cancelled")
    df["is_returned"] = df["status_group"].eq("Returned")
    # Net = money the seller keeps: not cancelled, returned, lost or damaged.
    lost = df["status_group"].isin(["Cancelled", "Returned", "Lost or damaged"])
    df["net_amount"] = df["amount"].where(~lost, 0).fillna(0)
    return df


def clean_stock(path: Path) -> pd.DataFrame:
    """Stock on hand, one row per SKU."""
    raw = pd.read_csv(path)
    df = raw.rename(columns={"SKU Code": "sku", "Stock": "stock", "Color": "color"})
    df = df[df["sku"].notna() & ~df["sku"].astype(str).str.startswith("#")]  # drop #REF! cells
    df = df.assign(sku=df["sku"].str.strip(), color=df["color"].str.strip().str.title())
    return df.groupby("sku", as_index=False).agg(stock=("stock", "sum"), color=("color", "first"))


def clean_international(path: Path) -> pd.DataFrame:
    """Wholesale export sales.

    The raw file is two tables stacked on top of each other. The second one
    repeats the first (17,103 of its 17,756 rows match on customer, date, style,
    pieces and amount), so only the first is kept to avoid double counting.
    """
    raw = pd.read_csv(path, low_memory=False)
    end = raw.index[raw["DATE"].eq("SKU")][0]
    df = raw.iloc[:end]
    out = pd.DataFrame({
        "sale_date": pd.to_datetime(df["DATE"], format="%m-%d-%y"),
        "customer": df["CUSTOMER"].str.strip().str.upper(),
        "style": df["Style"].str.strip(),
        "size": df["Size"].str.strip(),
        "pieces": pd.to_numeric(df["PCS"], errors="coerce"),
        "gross_amount": pd.to_numeric(df["GROSS AMT"], errors="coerce"),
    })
    # Real people and shops are named here, so replace names with codes.
    names = {n: f"CUST_{i:03d}" for i, n in enumerate(sorted(out["customer"].unique()), 1)}
    out["customer"] = out["customer"].map(names)
    return out.rename(columns={"customer": "customer_code"})


TABLES = ("orders", "stock", "international")
CLEAN = Path(__file__).resolve().parents[1] / "data" / "clean"


def load_all(raw_dir: str | Path) -> dict[str, pd.DataFrame]:
    """Use the raw Kaggle files when they are there, otherwise the included clean copy."""
    raw_dir = Path(raw_dir)
    if (raw_dir / "Amazon Sale Report.csv").exists():
        return {
            "orders": clean_orders(raw_dir / "Amazon Sale Report.csv"),
            "stock": clean_stock(raw_dir / "Sale Report.csv"),
            "international": clean_international(raw_dir / "International sale Report.csv"),
        }
    dates = {"orders": ["order_date"], "stock": [], "international": ["sale_date"]}
    # Only an empty cell means missing, so text such as "NA" is kept as it is.
    return {t: pd.read_csv(CLEAN / f"{t}.csv.gz", parse_dates=dates[t], keep_default_na=False, na_values=[""]) for t in TABLES}


if __name__ == "__main__":
    CLEAN.mkdir(parents=True, exist_ok=True)
    for name, table in load_all(CLEAN.parent / "raw").items():
        table.to_csv(CLEAN / f"{name}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
        print(name, len(table), "rows saved")
