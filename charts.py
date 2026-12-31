"""One function per required chart. Each returns a Matplotlib figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

sns.set_theme(style="whitegrid", palette="crest")
MAIN = "#2a7f8e"

def _new(title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    return fig, ax

def _sample(df):
    return df.sample(min(len(df), 5000), random_state=1)

def _top(df, col="category", n=8):
    return df[col].astype(str).value_counts().head(n).index.tolist()

def pie(df):
    s = df["payment_method"].astype(str).value_counts()
    top = s.head(5).copy()
    if len(s) > 5:
        top["Other"] = s.iloc[5:].sum()
    fig, ax = _new("Share of items by payment method")
    ax.pie(top, autopct="%1.0f%%", colors=sns.color_palette("crest", len(top)))
    ax.legend(top.index, loc="center left", bbox_to_anchor=(1, .5))
    return fig

def histogram(df):
    fig, ax = _new("Item price distribution", "Price (PKR, log scale)", "Items")
    sns.histplot(x=df.loc[df["price"] > 0, "price"], bins=40, log_scale=True, color=MAIN, ax=ax)
    return fig

def line(df):
    fig, ax = _new("Monthly revenue trend", "Month", "Revenue (PKR, millions)")
    (df.resample("MS", on="created_at")["revenue"].sum() / 1e6).plot(ax=ax, marker="o", color=MAIN)
    ax.set_xlabel("Month")
    return fig

def bar(df):
    s = df.groupby("category", observed=True)["revenue"].sum().nlargest(10) / 1e6
    fig, ax = _new("Top categories by revenue", "Revenue (PKR, millions)", "Category")
    sns.barplot(x=s.values, y=s.index.astype(str), color=MAIN, ax=ax)
    return fig

def scatter(df):
    d = _sample(df[(df["price"] > 0) & (df["revenue"] > 0)])
    fig, ax = _new("Price vs item revenue (sample)", "Price (PKR)", "Revenue (PKR)")
    sns.scatterplot(data=d, x="price", y="revenue", hue=d["status_group"].astype(str), s=12, ax=ax)
    ax.set(xscale="log", yscale="log")
    return fig

def _dist(df, kind, title):
    d = _sample(df[df["price"] > 0])
    fig, ax = _new(title, "Price (PKR, log scale)", "Category")
    kind(data=d, x="price", y=d["category"].astype(str), order=_top(d), color=MAIN, log_scale=True, ax=ax)
    return fig

def box(df):
    return _dist(df, sns.boxplot, "Price spread and outliers by category")

def violin(df):
    return _dist(df, sns.violinplot, "Price density by category")

def heatmap(df):
    fig, ax = _new("Correlation of numerical features")
    cols = ["price", "qty_ordered", "discount_amount", "revenue", "month"]
    sns.heatmap(df[cols].corr(), annot=True, fmt=".2f", cmap="crest", ax=ax)
    return fig

def area(df):
    s = df.resample("MS", on="created_at")["revenue"].sum().cumsum() / 1e6
    fig, ax = _new("Cumulative revenue", "Month", "Revenue (PKR, millions)")
    ax.fill_between(s.index, s.values, color=MAIN, alpha=.6)
    fig.autofmt_xdate()
    return fig

def count(df):
    fig, ax = _new("Items by order status", "Status", "Items")
    sns.countplot(x=df["status_group"].astype(str), color=MAIN, ax=ax)
    return fig
