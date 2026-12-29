"""Tests for the cleaning rules.

The first group uses a tiny invented file, so it runs anywhere, including GitHub
Actions. The last test checks the real data included in data/clean.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from clean import clean_international, clean_orders, clean_stock, load_all  # noqa: E402

HEAD = ["index", "Order ID", "Date", "Status", "Fulfilment", "Sales Channel ", "ship-service-level", "Style", "SKU", "Category", "Size", "Qty", "Amount",
        "ship-city", "ship-state", "promotion-ids", "B2B"]


def order(i, status, qty, amount, state, promo="P1"):
    return [i, f"TEST-{i}", "04-05-22", status, "Merchant", "Amazon.in", "Standard", "S1", "S1-M", "kurta", "M", qty, amount, " pune ", state, promo, False]


@pytest.fixture
def orders(tmp_path):
    rows = [order(0, "Shipped", 1, 500, "MAHARASHTRA"), order(1, "Cancelled", 0, None, "rajsthan", None), order(2, "Shipped - Returned to Seller", 1, 400, "New Delhi"),
            order(3, "Cancelled", 1, 300, "PB"), order(4, "Shipped", 1, 200, None)]
    f = tmp_path / "o.csv"; pd.DataFrame(rows, columns=HEAD).to_csv(f, index=False)
    return clean_orders(f)


def test_states_get_one_official_name(orders):
    assert list(orders["state"]) == ["Maharashtra", "Rajasthan", "Delhi", "Punjab", "Unknown"]


def test_blank_amount_is_not_invented(orders):
    assert pd.isna(orders.loc[1, "amount"])


def test_net_sales_exclude_cancelled_and_returned(orders):
    assert orders["net_amount"].sum() == 700


def test_order_numbers_are_hidden(orders):
    assert not orders["order_key"].str.contains("TEST").any()
    assert orders["order_key"].is_unique


def test_unknown_status_is_rejected(tmp_path):
    f = tmp_path / "o.csv"; pd.DataFrame([order(0, "Teleported", 1, 5, "GOA")], columns=HEAD).to_csv(f, index=False)
    with pytest.raises(ValueError, match="Teleported"):
        clean_orders(f)


def test_stock_drops_broken_excel_cells(tmp_path):
    f = tmp_path / "s.csv"; pd.DataFrame({"SKU Code": ["A", "#REF!", None, "A"], "Stock": [2, 9, 9, 3], "Color": ["red"] * 4}).to_csv(f, index=False)
    assert clean_stock(f)[["sku", "stock"]].values.tolist() == [["A", 5]]


def test_second_stacked_table_is_not_double_counted(tmp_path):
    f = tmp_path / "i.csv"; c = ["DATE", "CUSTOMER", "Style", "Size", "PCS", "GROSS AMT"]
    pd.DataFrame([["06-05-21", "Test Shop", "S1", "M", "1.00", "600"], ["SKU"] + [None] * 5, ["Test Shop", "06-05-21", "S1", "1.00", "600", None]], columns=c).to_csv(f, index=False)
    out = clean_international(f)
    assert out["gross_amount"].tolist() == [600] and out["customer_code"].tolist() == ["CUST_001"]


def test_included_data_matches_known_totals():
    o = load_all(ROOT / "data" / "raw")["orders"]
    assert len(o) == 128_975 and o["order_key"].nunique() == 120_378
    assert round(o["amount"].sum()) == 78_592_678
    assert int(o["is_cancelled"].sum()) == 18_332
    assert o.loc[o["state"] != "Unknown", "state"].nunique() == 36
