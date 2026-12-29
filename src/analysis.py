"""Exploratory analysis and hypothesis tests on Amazon.in order lines."""
import argparse
import json
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from clean import load_all

ROOT = Path(__file__).resolve().parents[1]
BLUE, ORANGE, GREY, INK, MUTED = "#257de0", "#f47230", "#c9cdd2", "#191919", "#666666"
FULL_DAYS = ("2022-04-01", "2022-06-28")  # 31 March and 29 June are partial days

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": GREY, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.titlelocation": "left", "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlepad": 14,
    "figure.dpi": 130, "savefig.bbox": "tight", "figure.facecolor": "white"})


def lakh(x):
    return f"{x / 1e5:,.1f}"


def barh(series, title, xlabel, fmt, highlight=(), size=(8, 4.2)):
    fig, ax = plt.subplots(figsize=size)
    s = series[::-1]
    ax.barh(s.index.astype(str), s.values, height=0.62, color=[BLUE if (not highlight or i in highlight) else GREY for i in s.index])
    for y, v in enumerate(s.values):
        ax.text(v, y, "  " + fmt(v), va="center", color=INK, fontsize=9)
    ax.set_title(title); ax.set_xlabel(xlabel); ax.tick_params(length=0); ax.margins(x=0.12)
    return fig


def daily_trend(o):
    d = o[o["order_date"].between(*FULL_DAYS)].groupby("order_date")["net_amount"].sum() / 1e5
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(d.index, d, color=GREY, lw=1.2, label="Daily net sales")
    ax.plot(d.index, d.rolling(7).mean(), color=BLUE, lw=2, label="7-day average")
    ax.set_ylim(0); ax.set_ylabel("INR lakh"); ax.legend(frameon=False, loc="lower left", ncol=2)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d %b"))
    ax.set_title("Sales peaked in early May, then settled lower")
    return fig


def pareto(o):
    s = o.groupby("style")["net_amount"].sum(); s = s[s > 0].sort_values(ascending=False)
    x, y = np.arange(1, len(s) + 1) / len(s) * 100, s.cumsum() / s.sum() * 100
    cut = x[np.argmax(y.to_numpy() >= 80)]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, y, color=BLUE, lw=2); ax.plot([cut, cut, 0], [0, 80, 80], color=MUTED, lw=1, ls=":")
    ax.plot(cut, 80, "o", color=BLUE, ms=8)
    ax.annotate(f"{cut:.0f}% of styles make\n80% of net sales", (cut, 80), (cut + 6, 55), color=INK)
    ax.set_xlim(0, 100); ax.set_ylim(0, 102); ax.set_xlabel("Styles, best sellers first (%)"); ax.set_ylabel("Share of net sales (%)")
    ax.set_title("A quarter of the catalogue carries the business")
    return fig


def mix_heatmap(o):
    top = o.groupby("state")["net_amount"].sum().nlargest(10).index
    cats = o.groupby("category")["net_amount"].sum().nlargest(4).index
    t = o[o["state"].isin(top)].pivot_table(index="state", columns="category", values="net_amount", aggfunc="sum")
    t = (t.div(t.sum(axis=1), axis=0) * 100).loc[top, cats]
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f3f8fe", "#84b9f3", "#1757ac"])
    fig, ax = plt.subplots(figsize=(7.5, 5)); ax.imshow(t, cmap=cmap, aspect="auto", vmin=0, vmax=65)
    ax.set_xticks(range(len(cats)), cats); ax.set_yticks(range(len(top)), top); ax.tick_params(length=0)
    for i in range(len(top)):
        for j in range(len(cats)):
            v = t.iloc[i, j]; ax.text(j, i, f"{v:.0f}%", ha="center", va="center", color="white" if v > 42 else INK)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title("North buys sets, South buys more kurtas and dresses")
    return fig


def charts(o):
    cat = o.groupby("category")["net_amount"].sum().sort_values(ascending=False).head(6)
    st = o.groupby("state")["net_amount"].sum().nlargest(10)
    size = o[~o["is_cancelled"]].groupby("size")["qty"].sum().reindex(["XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL", "6XL", "Free"])
    size = size / size.sum() * 100
    can = o.groupby("fulfilment")["is_cancelled"].mean().sort_values(ascending=False) * 100
    can.index = can.index.map({"Merchant": "Shipped by seller", "Amazon": "Shipped by Amazon"})
    return {
        "01_daily_trend": daily_trend(o),
        "02_category_sales": barh(cat / 1e5, "Sets and kurtas make 77% of net sales", "Net sales, INR lakh", lambda v: f"{v:,.0f}", ("Set", "Kurta")),
        "03_top_states": barh(st / 1e5, "Three states bring in 40% of net sales", "Net sales, INR lakh", lambda v: f"{v:,.0f}", tuple(st.index[:3])),
        "04_size_curve": barh(size, "M, L and XL are half of all units", "Share of units sold (%)", lambda v: f"{v:.1f}%", ("M", "L", "XL")),
        "05_pareto": pareto(o),
        "06_cancellation_by_shipper": barh(can, "Seller-shipped orders cancel more often", "Order lines cancelled (%)", lambda v: f"{v:.1f}%", ("Shipped by seller",), (8, 2.2)),
        "07_state_category_mix": mix_heatmap(o),
    }


def tests(o):
    out = {}
    tab = pd.crosstab(o["fulfilment"], o["is_cancelled"])
    chi2, p, _, _ = stats.chi2_contingency(tab)
    a, b = tab.loc["Merchant"], tab.loc["Amazon"]
    out["cancellation_seller_vs_amazon"] = {
        "test": "chi-square", "seller_rate": round(a[True] / a.sum(), 4), "amazon_rate": round(b[True] / b.sum(), 4),
        "p_value": float(p), "cramers_v": round(float(np.sqrt(chi2 / tab.to_numpy().sum())), 3),
        "odds_ratio": round(float(a[True] * b[False] / (a[False] * b[True])), 2)}
    # Is the gap only because sellers ship different products to different places?
    m = o.assign(y=o["is_cancelled"].astype(int), seller=o["fulfilment"].eq("Merchant").astype(int),
                 region=o["state"].where(o["state"].isin(o["state"].value_counts().index[:15]), "Other"),
                 cat=o["category"].where(o["category"].isin(["Set", "Kurta", "Western Dress", "Top"]), "Other"),
                 month=o["order_date"].dt.month.astype(str))
    fit = smf.logit("y ~ seller + C(cat) + C(region) + C(month) + C(size)", m[m["order_date"] >= FULL_DAYS[0]]).fit(disp=0)
    lo, hi = np.exp(fit.conf_int().loc["seller"])
    out["same_gap_after_controls"] = {"test": "logistic regression", "controls": "category, state, month, size",
                                      "odds_ratio": round(float(np.exp(fit.params["seller"])), 2),
                                      "ci_95": [round(float(lo), 2), round(float(hi), 2)]}
    ord_ = o.groupby("order_key").agg(b2b=("is_b2b", "max"), v=("net_amount", "sum")); ord_ = ord_[ord_["v"] > 0]
    x, y = ord_.loc[ord_["b2b"], "v"], ord_.loc[~ord_["b2b"], "v"]
    u, p = stats.mannwhitneyu(x, y)
    out["order_value_b2b_vs_b2c"] = {"test": "Mann-Whitney U", "median_b2b": float(x.median()), "median_b2c": float(y.median()),
                                     "p_value": float(p), "rank_biserial": round(float(2 * u / (len(x) * len(y)) - 1), 3)}
    d = o[o["order_date"].between(*FULL_DAYS)].groupby("order_date")["net_amount"].sum().reset_index()
    d["t"] = np.arange(len(d)); d["dow"] = d["order_date"].dt.dayofweek
    fit = smf.ols("net_amount ~ t + C(dow)", d).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    out["daily_sales_trend"] = {"test": "OLS with weekday effects, HAC errors", "inr_per_day": round(float(fit.params["t"])),
                                "ci_95": [round(float(v)) for v in fit.conf_int().loc["t"]], "p_value": float(fit.pvalues["t"])}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", default=ROOT / "data" / "raw")
    orders = load_all(ap.parse_args().raw)["orders"]
    for name, fig in charts(orders).items():
        fig.savefig(ROOT / "charts" / f"{name}.png"); plt.close(fig)
    res = tests(orders)
    (ROOT / "reports" / "statistical_tests.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
